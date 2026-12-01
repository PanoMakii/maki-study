import json
import uuid
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from app.database import get_db_connection

router = APIRouter(prefix="/api/exams", tags=["Exam Simulator"])

class GenerateExamRequest(BaseModel):
    course_id: str
    difficulty: Optional[str] = "exam_standard"
    question_count: Optional[int] = 20
    duration_minutes: Optional[int] = 30
    exam_mode: Optional[str] = "cbt"  # "cbt", "written", or "all"

class SubmitExamRequest(BaseModel):
    course_id: str
    exam_title: str
    duration_minutes: int
    answers: List[Dict[str, Any]] # [{"question_id": str, "user_answer": str}]
    flagged_ids: Optional[List[str]] = []

@router.post("/generate")
def generate_mock_exam(payload: GenerateExamRequest) -> Dict[str, Any]:
    conn = get_db_connection()
    mode = (payload.exam_mode or "cbt").lower()
    
    # Filter clause based on exam_mode
    if mode == "written":
        type_filter = "AND q.question_type = 'written'"
        mode_label = "Paper II (Written Theory)"
    elif mode == "cbt":
        type_filter = "AND q.question_type != 'written'"
        mode_label = "Paper I (CBT Hall)"
    else:
        type_filter = ""
        mode_label = "Integrated (CBT & Theory)"

    if payload.course_id == "all" or payload.course_id == "course_all":
        actual_course_id = "course_all"
        course_code = "COMPREHENSIVE"
        course_title = f"Integrated Radiography {mode_label} Mock Exam"
        
        # Primary query with type filter
        questions = conn.execute(f"""
            SELECT q.*, t.title as topic_title
            FROM questions q
            JOIN topics t ON q.topic_id = t.id
            WHERE 1=1 {type_filter}
            ORDER BY RANDOM()
            LIMIT ?
        """, (payload.question_count,)).fetchall()

        # Fallback if specific type count is smaller than requested count
        if len(questions) < payload.question_count and mode != "written":
            questions = conn.execute("""
                SELECT q.*, t.title as topic_title
                FROM questions q
                JOIN topics t ON q.topic_id = t.id
                ORDER BY RANDOM()
                LIMIT ?
            """, (payload.question_count,)).fetchall()
    else:
        actual_course_id = payload.course_id
        course = conn.execute("SELECT * FROM courses WHERE id = ?", (payload.course_id,)).fetchone()
        if not course:
            conn.close()
            raise HTTPException(status_code=404, detail="Course not found")
        course_code = course["code"]
        course_title = f"{course['title']} ({mode_label})"

        questions = conn.execute(f"""
            SELECT q.*, t.title as topic_title
            FROM questions q
            JOIN topics t ON q.topic_id = t.id
            WHERE q.course_id = ? {type_filter}
            ORDER BY RANDOM()
            LIMIT ?
        """, (payload.course_id, payload.question_count)).fetchall()

        # Fallback if no questions matched the mode
        if len(questions) == 0:
            questions = conn.execute("""
                SELECT q.*, t.title as topic_title
                FROM questions q
                JOIN topics t ON q.topic_id = t.id
                WHERE q.course_id = ?
                ORDER BY RANDOM()
                LIMIT ?
            """, (payload.course_id, payload.question_count)).fetchall()

    conn.close()

    formatted_q = []
    for q in questions:
        rubric_points = []
        if q["marking_rubric_json"]:
            try:
                rubric_data = json.loads(q["marking_rubric_json"])
                if isinstance(rubric_data, dict):
                    rubric_points = rubric_data.get("key_points", [])
                elif isinstance(rubric_data, list):
                    rubric_points = rubric_data
            except Exception:
                pass

        formatted_q.append({
            "id": q["id"],
            "topic_id": q["topic_id"],
            "topic_title": q["topic_title"],
            "course_id": q["course_id"],
            "question_text": q["question_text"],
            "question_type": q["question_type"],
            "difficulty": q["difficulty"],
            "options": json.loads(q["options_json"] or "[]"),
            "correct_answer": q["correct_answer"],
            "explanation": q["explanation"],
            "marking_rubric": rubric_points
        })

    return {
        "course_id": actual_course_id,
        "course_code": course_code,
        "course_title": course_title,
        "duration_minutes": payload.duration_minutes,
        "total_questions": len(formatted_q),
        "questions": formatted_q
    }

@router.post("/submit")
def submit_mock_exam(payload: SubmitExamRequest) -> Dict[str, Any]:
    conn = get_db_connection()
    exam_id = f"exam_{uuid.uuid4().hex[:10]}"
    total_q = len(payload.answers)
    score = 0.0
    results = []
    topic_performance: Dict[str, Dict[str, int]] = {}

    course_id = "course_all" if payload.course_id in ["all", "course_all"] else payload.course_id
    flagged_set = set(payload.flagged_ids or [])

    for ans in payload.answers:
        q_id = ans["question_id"]
        user_val = str(ans.get("user_answer", "")).strip()
        is_flagged = q_id in flagged_set

        q = conn.execute("""
            SELECT q.*, t.title as topic_title FROM questions q JOIN topics t ON q.topic_id = t.id WHERE q.id = ?
        """, (q_id,)).fetchone()

        if not q:
            continue

        topic_title = q["topic_title"]
        if topic_title not in topic_performance:
            topic_performance[topic_title] = {"correct": 0, "total": 0}
        topic_performance[topic_title]["total"] += 1

        rubric_points = []
        if q["marking_rubric_json"]:
            try:
                rubric_data = json.loads(q["marking_rubric_json"])
                if isinstance(rubric_data, dict):
                    rubric_points = rubric_data.get("key_points", [])
                elif isinstance(rubric_data, list):
                    rubric_points = rubric_data
            except Exception:
                pass

        is_corr = False
        if q["question_type"] in ['mcq', 'true_false']:
            is_corr = (user_val.lower() == q["correct_answer"].strip().lower()) or (user_val[:2].lower() == q["correct_answer"][:2].lower())
        elif q["question_type"] == 'written':
            # Intelligent evaluation for written/essay questions
            if len(user_val) > 20:
                user_lower = user_val.lower()
                matched_points = 0
                for kp in rubric_points:
                    keywords = [w.lower() for w in kp.replace('[', ' ').replace(']', ' ').split() if len(w) > 4]
                    if any(kw in user_lower for kw in keywords):
                        matched_points += 1
                if rubric_points:
                    is_corr = matched_points >= max(1, len(rubric_points) // 2)
                else:
                    is_corr = len(user_val) > 40
            else:
                is_corr = False
        else:
            is_corr = user_val.lower() == q["correct_answer"].strip().lower()

        if is_corr:
            score += 1.0
            topic_performance[topic_title]["correct"] += 1

        # Save BOTH failed AND flagged questions to My Mistakes so user can review & resolve them later
        if (not is_corr) or is_flagged:
            note_val = user_val if not is_corr else f"{user_val or '(Answered)'} [Flagged for Review]"
            conn.execute("""
                INSERT INTO my_mistakes (id, question_id, topic_id, course_id, user_last_answer, correct_answer, explanation, mistake_count, is_resolved, last_attempted_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1, 0, CURRENT_TIMESTAMP)
                ON CONFLICT(question_id) DO UPDATE SET
                    user_last_answer = excluded.user_last_answer,
                    mistake_count = mistake_count + 1,
                    is_resolved = 0,
                    last_attempted_at = CURRENT_TIMESTAMP
            """, (f"mstk_{q_id}", q_id, q["topic_id"], q["course_id"], note_val, q["correct_answer"], q["explanation"]))

        results.append({
            "question_id": q_id,
            "topic_title": topic_title,
            "question_text": q["question_text"],
            "question_type": q["question_type"],
            "options": json.loads(q["options_json"] or "[]"),
            "user_answer": user_val,
            "correct_answer": q["correct_answer"],
            "is_correct": is_corr,
            "explanation": q["explanation"],
            "marking_rubric": rubric_points
        })

    percentage = round((score / max(1, total_q)) * 100, 1)
    passed = percentage >= 50.0

    weak_topics = [t for t, stats in topic_performance.items() if (stats["correct"] / max(1, stats["total"])) < 0.6]

    conn.execute("""
        INSERT INTO exam_attempts (id, course_id, title, duration_minutes, total_questions, score, percentage, passed, weak_topics_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (exam_id, course_id, payload.exam_title, payload.duration_minutes, total_q, score, percentage, 1 if passed else 0, json.dumps(weak_topics)))

    conn.commit()
    conn.close()

    return {
        "exam_id": exam_id,
        "score": score,
        "total_questions": total_q,
        "percentage": percentage,
        "passed": passed,
        "weak_topics": weak_topics,
        "results": results
    }

@router.get("/history")
def get_exam_history() -> List[Dict[str, Any]]:
    conn = get_db_connection()
    rows = conn.execute("""
        SELECT e.*, c.code as course_code, c.title as course_title
        FROM exam_attempts e
        LEFT JOIN courses c ON e.course_id = c.id
        ORDER BY e.completed_at DESC
        LIMIT 50
    """).fetchall()
    conn.close()

    history = []
    for r in rows:
        history.append({
            "id": r["id"],
            "course_id": r["course_id"],
            "course_code": r["course_code"] or "COMP",
            "course_title": r["course_title"] or r["title"],
            "title": r["title"],
            "duration_minutes": r["duration_minutes"],
            "total_questions": r["total_questions"],
            "score": r["score"],
            "percentage": r["percentage"],
            "passed": bool(r["passed"]),
            "weak_topics": json.loads(r["weak_topics_json"] or "[]"),
            "completed_at": r["completed_at"]
        })
    return history
