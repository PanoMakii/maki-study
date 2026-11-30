import json
import uuid
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from app.database import get_db_connection
from app.services.ai_service import ai_service

router = APIRouter(prefix="/api/quizzes", tags=["Quizzes"])

class QuizSubmission(BaseModel):
    topic_id: str
    duration_seconds: int = 0
    answers: List[Dict[str, Any]] # [{"question_id": str, "user_answer": str}]

class WrittenEvaluationRequest(BaseModel):
    question_id: str
    user_answer: str

@router.get("/topic/{topic_id}")
def get_topic_quiz(topic_id: str) -> Dict[str, Any]:
    conn = get_db_connection()
    # Check if questions already exist for this topic
    questions = conn.execute("""
        SELECT * FROM questions WHERE topic_id = ? ORDER BY id ASC
    """, (topic_id,)).fetchall()

    if questions:
        formatted = []
        for q in questions:
            formatted.append({
                "id": q["id"],
                "topic_id": q["topic_id"],
                "course_id": q["course_id"],
                "question_text": q["question_text"],
                "question_type": q["question_type"],
                "difficulty": q["difficulty"],
                "options": json.loads(q["options_json"] or "[]"),
                "correct_answer": q["correct_answer"],
                "explanation": q["explanation"],
                "source_reference": q["source_reference"]
            })
        conn.close()
        return {"topic_id": topic_id, "questions": formatted, "count": len(formatted)}

    # If no questions exist, generate them from lesson or sections
    topic = conn.execute("""
        SELECT t.*, c.code as course_code FROM topics t JOIN courses c ON t.course_id = c.id WHERE t.id = ?
    """, (topic_id,)).fetchone()

    if not topic:
        conn.close()
        raise HTTPException(status_code=404, detail="Topic not found")

    lesson = conn.execute("SELECT detailed_notes_markdown FROM generated_lessons WHERE topic_id = ?", (topic_id,)).fetchone()
    if lesson:
        context = lesson["detailed_notes_markdown"]
    else:
        sections = conn.execute("SELECT content FROM document_sections WHERE topic_id = ? LIMIT 10", (topic_id,)).fetchall()
        context = "\n".join([s["content"] for s in sections]) or topic["title"]

    conn.close()

    generated_q_list = ai_service.generate_quiz(topic["course_code"], topic["title"], context, question_count=5)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    saved_questions = []

    for idx, q_data in enumerate(generated_q_list, 1):
        q_id = f"q_{topic_id}_{idx}_{uuid.uuid4().hex[:6]}"
        opts = json.dumps(q_data.get("options", []))
        rubric = json.dumps(q_data.get("marking_rubric", []))
        
        cursor.execute("""
            INSERT INTO questions (
                id, topic_id, course_id, question_text, question_type,
                difficulty, options_json, correct_answer, explanation,
                marking_rubric_json, source_reference
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            q_id, topic_id, topic["course_id"], q_data["question_text"],
            q_data.get("question_type", "mcq"), q_data.get("difficulty", "intermediate"),
            opts, q_data["correct_answer"], q_data["explanation"],
            rubric, q_data.get("source_reference", topic["title"])
        ))
        saved_questions.append({
            "id": q_id,
            "topic_id": topic_id,
            "course_id": topic["course_id"],
            "question_text": q_data["question_text"],
            "question_type": q_data.get("question_type", "mcq"),
            "difficulty": q_data.get("difficulty", "intermediate"),
            "options": q_data.get("options", []),
            "correct_answer": q_data["correct_answer"],
            "explanation": q_data["explanation"],
            "source_reference": q_data.get("source_reference", topic["title"])
        })

    conn.commit()
    conn.close()
    return {"topic_id": topic_id, "questions": saved_questions, "count": len(saved_questions)}

@router.post("/evaluate-written")
def evaluate_written(payload: WrittenEvaluationRequest):
    conn = get_db_connection()
    q = conn.execute("SELECT * FROM questions WHERE id = ?", (payload.question_id,)).fetchone()
    conn.close()

    if not q:
        raise HTTPException(status_code=404, detail="Question not found")

    rubric = json.loads(q["marking_rubric_json"] or "[]")
    result = ai_service.evaluate_written_answer(
        question_text=q["question_text"],
        marking_rubric=rubric,
        expected_answer=q["correct_answer"],
        user_answer=payload.user_answer
    )
    return result

@router.post("/submit")
def submit_quiz(submission: QuizSubmission) -> Dict[str, Any]:
    conn = get_db_connection()
    attempt_id = f"att_{uuid.uuid4().hex[:10]}"
    
    total_q = len(submission.answers)
    score = 0.0
    evaluated_answers = []

    topic = conn.execute("SELECT course_id FROM topics WHERE id = ?", (submission.topic_id,)).fetchone()
    course_id = topic["course_id"] if topic else "course_ref"

    for ans in submission.answers:
        q_id = ans["question_id"]
        user_val = str(ans.get("user_answer", "")).strip()

        q = conn.execute("SELECT * FROM questions WHERE id = ?", (q_id,)).fetchone()
        if not q:
            continue

        q_type = q["question_type"]
        is_corr = False
        marks = 0.0
        feedback = ""

        if q_type == "mcq" or q_type == "true_false":
            correct_val = q["correct_answer"].strip()
            # Compare letter prefix or exact content
            is_corr = (user_val.lower() == correct_val.lower()) or (user_val[:2].lower() == correct_val[:2].lower() and len(user_val) > 1)
            marks = 1.0 if is_corr else 0.0
            feedback = "Correct!" if is_corr else f"Expected: {q['correct_answer']}"
        elif q_type == "fill_in_the_gap":
            is_corr = user_val.lower() == q["correct_answer"].strip().lower()
            marks = 1.0 if is_corr else 0.0
            feedback = "Correct term!" if is_corr else f"Expected: {q['correct_answer']}"
        else: # written / scenario
            eval_res = ai_service.evaluate_written_answer(
                question_text=q["question_text"],
                marking_rubric=json.loads(q["marking_rubric_json"] or "[]"),
                expected_answer=q["correct_answer"],
                user_answer=user_val
            )
            marks = eval_res["score"] / max(1.0, eval_res["max_score"])
            is_corr = eval_res["is_correct"]
            feedback = eval_res["feedback"]

        score += marks
        evaluated_answers.append({
            "question_id": q_id,
            "user_answer": user_val,
            "is_correct": is_corr,
            "marks_awarded": marks,
            "correct_answer": q["correct_answer"],
            "explanation": q["explanation"],
            "feedback": feedback
        })

        # Record mistake in "My Mistakes" if incorrect
        if not is_corr:
            conn.execute("""
                INSERT INTO my_mistakes (id, question_id, topic_id, course_id, user_last_answer, correct_answer, explanation, mistake_count, is_resolved, last_attempted_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1, 0, CURRENT_TIMESTAMP)
                ON CONFLICT(question_id) DO UPDATE SET
                    user_last_answer = excluded.user_last_answer,
                    mistake_count = mistake_count + 1,
                    is_resolved = 0,
                    last_attempted_at = CURRENT_TIMESTAMP
            """, (f"mstk_{q_id}", q_id, submission.topic_id, course_id, user_val, q["correct_answer"], q["explanation"]))

    percentage = round((score / max(1, total_q)) * 100, 1)

    # Save attempt
    conn.execute("""
        INSERT INTO quiz_attempts (id, topic_id, course_id, score, total_questions, percentage, duration_seconds)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (attempt_id, submission.topic_id, course_id, score, total_q, percentage, submission.duration_seconds))

    for item in evaluated_answers:
        conn.execute("""
            INSERT INTO quiz_answers (id, attempt_id, question_id, user_answer, is_correct, marks_awarded, evaluation_feedback)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (f"ans_{uuid.uuid4().hex[:8]}", attempt_id, item["question_id"], item["user_answer"], 1 if item["is_correct"] else 0, item["marks_awarded"], item["feedback"]))

    # Update topic mastery score
    status = "mastered" if percentage >= 80.0 else ("studied" if percentage >= 50.0 else "needs_revision")
    conn.execute("""
        UPDATE topics 
        SET mastery_score = ?, status = ?, last_studied_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (percentage, status, submission.topic_id))

    conn.commit()
    conn.close()

    return {
        "attempt_id": attempt_id,
        "score": score,
        "total_questions": total_q,
        "percentage": percentage,
        "status": status,
        "results": evaluated_answers
    }
