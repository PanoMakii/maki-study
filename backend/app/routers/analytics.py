import io
import csv
from fastapi import APIRouter, Response
from typing import Dict, Any, List
from app.database import get_db_connection

router = APIRouter(prefix="/api/analytics", tags=["CGPA & Study Analytics"])

@router.get("/cgpa")
def get_cgpa_forecast() -> Dict[str, Any]:
    conn = get_db_connection()
    courses = conn.execute("""
        SELECT id, code, title, credit_units, color
        FROM courses
        WHERE id != 'course_all' AND code != 'COMP'
        ORDER BY code ASC
    """).fetchall()

    course_analytics = []
    total_quality_points = 0.0
    total_credits = 0

    for c in courses:
        cid = c["id"]
        credits = c["credit_units"] or 2

        # 1. Average quiz performance
        quiz_row = conn.execute("""
            SELECT AVG(percentage) as avg_quiz, count(*) as attempts
            FROM quiz_attempts
            WHERE course_id = ?
        """, (cid,)).fetchone()
        avg_quiz = quiz_row["avg_quiz"]

        # 2. Average exam performance
        exam_row = conn.execute("""
            SELECT AVG(percentage) as avg_exam, count(*) as attempts
            FROM exam_attempts
            WHERE course_id = ?
        """, (cid,)).fetchone()
        avg_exam = exam_row["avg_exam"]

        # 3. Topic completion
        topic_stats = conn.execute("""
            SELECT 
                COUNT(*) as total_topics,
                COUNT(CASE WHEN status IN ('studied', 'mastered') THEN 1 END) as completed_topics
            FROM topics
            WHERE course_id = ?
        """, (cid,)).fetchone()

        completion_ratio = (topic_stats["completed_topics"] / max(1, topic_stats["total_topics"])) if topic_stats else 0.0

        # Weighted projected score:
        # If student has quiz/exam attempts, blend score with completion
        if avg_exam is not None and avg_quiz is not None:
            projected_score = (avg_exam * 0.6) + (avg_quiz * 0.3) + (completion_ratio * 10)
        elif avg_exam is not None:
            projected_score = (avg_exam * 0.8) + (completion_ratio * 20)
        elif avg_quiz is not None:
            projected_score = (avg_quiz * 0.7) + (completion_ratio * 30)
        else:
            # Baseline baseline score based on completion
            projected_score = min(65.0, 45.0 + (completion_ratio * 40))

        projected_score = min(100.0, round(projected_score, 1))

        # Grade Point & Grade Letter (Nigerian 5.0 scale)
        if projected_score >= 70.0:
            grade_letter = "A"
            grade_point = 5.0
            status = "Strong / Distinction Track"
        elif projected_score >= 60.0:
            grade_letter = "B"
            grade_point = 4.0
            status = "Good / Credit Track"
        elif projected_score >= 50.0:
            grade_letter = "C"
            grade_point = 3.0
            status = "Moderate / Review Needed"
        elif projected_score >= 45.0:
            grade_letter = "D"
            grade_point = 2.0
            status = "At Risk / Urgent Revision"
        else:
            grade_letter = "F"
            grade_point = 0.0
            status = "Critical Risk / Below Pass"

        quality_point = grade_point * credits
        total_quality_points += quality_point
        total_credits += credits

        course_analytics.append({
            "course_id": cid,
            "code": c["code"],
            "title": c["title"],
            "color": c["color"],
            "credit_units": credits,
            "projected_score": projected_score,
            "grade_letter": grade_letter,
            "grade_point": grade_point,
            "status": status,
            "total_topics": topic_stats["total_topics"] if topic_stats else 0,
            "completed_topics": topic_stats["completed_topics"] if topic_stats else 0
        })

    conn.close()

    cgpa = round(total_quality_points / max(1, total_credits), 2)

    if cgpa >= 4.50:
        degree_class = "First Class Honours (Distinction)"
        class_color = "text-emerald-700 bg-emerald-50 border-emerald-300"
    elif cgpa >= 3.50:
        degree_class = "Second Class Honours (Upper Division)"
        class_color = "text-blue-700 bg-blue-50 border-blue-300"
    elif cgpa >= 2.40:
        degree_class = "Second Class Honours (Lower Division)"
        class_color = "text-amber-700 bg-amber-50 border-amber-300"
    elif cgpa >= 1.50:
        degree_class = "Third Class Honours"
        class_color = "text-orange-700 bg-orange-50 border-orange-300"
    else:
        degree_class = "Probation / Resit Required"
        class_color = "text-rose-700 bg-rose-50 border-rose-300"

    # Identify courses with risk (score < 60)
    risk_courses = [c["code"] for c in course_analytics if c["projected_score"] < 60.0]

    return {
        "cgpa": cgpa,
        "max_gpa": 5.0,
        "total_credits": total_credits,
        "degree_class": degree_class,
        "class_color": class_color,
        "risk_courses": risk_courses,
        "courses": course_analytics
    }

@router.get("/export-anki")
def export_anki_deck():
    conn = get_db_connection()
    cards = conn.execute("""
        SELECT f.front_term, f.back_definition, f.mnemonic_hint, c.code as course_code
        FROM flashcards f
        JOIN courses c ON f.course_id = c.id
    """).fetchall()

    questions = conn.execute("""
        SELECT q.question_text, q.correct_answer, q.explanation, c.code as course_code
        FROM questions q
        JOIN courses c ON q.course_id = c.id
        WHERE q.question_type = 'mcq'
    """).fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output, delimiter="\t") # Anki tab-delimited

    # Header comments
    writer.writerow(["#separator:tab"])
    writer.writerow(["#html:true"])
    writer.writerow(["#tags column:4"])

    # Export Flashcards
    for c in cards:
        front = f"<b>[{c['course_code']}]</b><br>{c['front_term']}"
        back = c["back_definition"].replace("\n", "<br>")
        if c["mnemonic_hint"]:
            back += f"<br><br><i>💡 Mnemonic: {c['mnemonic_hint']}</i>"
        tag = f"MAKI_Study {c['course_code']}"
        writer.writerow([front, back, "", tag])

    # Export Questions
    for q in questions:
        front = f"<b>[{q['course_code']} Past Question]</b><br>{q['question_text']}"
        back = f"<b>Answer:</b> {q['correct_answer']}<br><br><b>Explanation:</b> {q['explanation']}"
        tag = f"MAKI_Questions {q['course_code']}"
        writer.writerow([front, back, "", tag])

    csv_data = output.getvalue()
    output.close()

    return Response(
        content=csv_data,
        media_type="text/tab-separated-values",
        headers={
            "Content-Disposition": "attachment; filename=\"MAKI_Study_Anki_Deck.txt\""
        }
    )
