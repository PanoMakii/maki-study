from fastapi import APIRouter, Query
from typing import List, Dict, Any
from app.database import get_db_connection

router = APIRouter(prefix="/api/search", tags=["Global Academic Search"])

@router.get("")
def global_search(q: str = Query(..., min_length=2, description="Search query keyword or phrase")) -> Dict[str, Any]:
    conn = get_db_connection()
    term = f"%{q.strip()}%"

    # 1. Search Curriculum Topics & Document Sections
    sec_rows = conn.execute("""
        SELECT ds.id, ds.section_title, ds.content, ds.page_number, ds.slide_number,
               t.id as topic_id, t.title as topic_title,
               c.code as course_code, c.color as course_color
        FROM document_sections ds
        JOIN topics t ON ds.topic_id = t.id
        JOIN courses c ON t.course_id = c.id
        WHERE ds.content LIKE ? OR ds.section_title LIKE ? OR t.title LIKE ?
        LIMIT 15
    """, (term, term, term)).fetchall()

    sections = []
    for r in sec_rows:
        # Generate snippet around the match
        content = r["content"] or ""
        lower_content = content.lower()
        lower_q = q.lower()
        idx = lower_content.find(lower_q)
        if idx != -1:
            start = max(0, idx - 60)
            end = min(len(content), idx + len(q) + 90)
            snippet = ("..." if start > 0 else "") + content[start:end].strip() + ("..." if end < len(content) else "")
        else:
            snippet = content[:150] + "..." if len(content) > 150 else content

        sections.append({
            "section_id": r["id"],
            "title": r["section_title"] or r["topic_title"],
            "snippet": snippet,
            "topic_id": r["topic_id"],
            "topic_title": r["topic_title"],
            "course_code": r["course_code"],
            "course_color": r["course_color"],
            "location": f"Page {r['page_number']}" if r["page_number"] else (f"Slide {r['slide_number']}" if r["slide_number"] else "Lecture Notes")
        })

    # 2. Search Questions
    q_rows = conn.execute("""
        SELECT q.id, q.question_text, q.question_type, q.correct_answer, q.explanation,
               t.id as topic_id, t.title as topic_title,
               c.code as course_code, c.color as course_color
        FROM questions q
        JOIN topics t ON q.topic_id = t.id
        JOIN courses c ON q.course_id = c.id
        WHERE q.question_text LIKE ? OR q.explanation LIKE ?
        LIMIT 10
    """, (term, term)).fetchall()

    questions = []
    for r in q_rows:
        questions.append({
            "question_id": r["id"],
            "question_text": r["question_text"],
            "question_type": r["question_type"],
            "correct_answer": r["correct_answer"],
            "explanation": r["explanation"][:150] + "..." if len(r["explanation"] or "") > 150 else r["explanation"],
            "topic_id": r["topic_id"],
            "topic_title": r["topic_title"],
            "course_code": r["course_code"],
            "course_color": r["course_color"]
        })

    # 3. Search Diagrams
    d_rows = conn.execute("""
        SELECT d.id, d.title, d.caption, d.file_path, d.diagram_type,
               t.id as topic_id, t.title as topic_title,
               c.code as course_code, c.color as course_color
        FROM diagrams d
        JOIN courses c ON d.course_id = c.id
        LEFT JOIN topics t ON d.topic_id = t.id
        WHERE d.title LIKE ? OR d.caption LIKE ?
        LIMIT 6
    """, (term, term)).fetchall()

    diagrams = []
    for r in d_rows:
        diagrams.append({
            "diagram_id": r["id"],
            "title": r["title"],
            "caption": r["caption"],
            "file_path": r["file_path"],
            "diagram_type": r["diagram_type"],
            "topic_id": r["topic_id"],
            "topic_title": r["topic_title"] or "Core Anatomy & Physiology",
            "course_code": r["course_code"],
            "course_color": r["course_color"]
        })

    conn.close()

    return {
        "query": q,
        "total_matches": len(sections) + len(questions) + len(diagrams),
        "sections": sections,
        "questions": questions,
        "diagrams": diagrams
    }
