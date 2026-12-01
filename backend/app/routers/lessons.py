import json
from fastapi import APIRouter, HTTPException, Response
from typing import Dict, Any
from app.database import get_db_connection
from app.services.ai_service import ai_service
from app.services.pdf_generator import pdf_generator

router = APIRouter(prefix="/api/lessons", tags=["Lessons"])

@router.get("/topic/{topic_id}")
def get_topic_lesson(topic_id: str) -> Dict[str, Any]:
    conn = get_db_connection()
    lesson = conn.execute("""
        SELECT gl.*, c.code as course_code, c.title as course_title, t.title as topic_title
        FROM generated_lessons gl
        JOIN courses c ON gl.course_id = c.id
        JOIN topics t ON gl.topic_id = t.id
        WHERE gl.topic_id = ?
    """, (topic_id,)).fetchone()

    if lesson:
        conn.close()
        return {
            **dict(lesson),
            "learning_objectives": json.loads(lesson["learning_objectives_json"]),
            "comparisons_tables": json.loads(lesson["comparisons_tables_json"] or "[]"),
            "exam_focus_points": json.loads(lesson["exam_focus_points_json"]),
            "source_references": json.loads(lesson["source_references_json"])
        }

    # If no generated lesson exists yet, fetch source context and generate!
    topic = conn.execute("""
        SELECT t.*, c.code as course_code, c.title as course_title
        FROM topics t
        JOIN courses c ON t.course_id = c.id
        WHERE t.id = ?
    """, (topic_id,)).fetchone()

    if not topic:
        conn.close()
        raise HTTPException(status_code=404, detail="Topic not found")

    sections = conn.execute("""
        SELECT content, section_title, page_number, slide_number 
        FROM document_sections 
        WHERE topic_id = ? 
        LIMIT 40
    """, (topic_id,)).fetchall()

    conn.close()

    source_text = "\n\n".join([f"[{s['section_title'] or 'Section'}]:\n{s['content']}" for s in sections])
    if not source_text.strip():
        source_text = f"Study guide and lecture notes for {topic['title']} in {topic['course_code']}."

    generated = ai_service.generate_lesson(topic["course_code"], topic["title"], source_text)

    # Save to database
    lesson_id = f"les_{topic_id}"
    conn = get_db_connection()
    conn.execute("""
        INSERT OR REPLACE INTO generated_lessons (
            id, topic_id, course_id, title, introduction,
            learning_objectives_json, foundation_concepts,
            detailed_notes_markdown, comparisons_tables_json,
            exam_focus_points_json, quick_revision_summary,
            source_references_json, ai_model_used, is_cached
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        lesson_id, topic_id, topic["course_id"], generated["title"],
        generated["introduction"], json.dumps(generated.get("learning_objectives", [])),
        generated.get("foundation_concepts", ""),
        generated.get("detailed_notes_markdown", ""),
        json.dumps(generated.get("comparisons_tables", [])),
        json.dumps(generated.get("exam_focus_points", [])),
        generated.get("quick_revision_summary", ""),
        json.dumps(generated.get("source_references", [])),
        generated.get("ai_model_used", "gemini-2.5-flash"),
        1 if generated.get("is_cached") else 0
    ))
    # Update topic status to currently studying if not started
    conn.execute("UPDATE topics SET status = 'currently_studying' WHERE id = ? AND status = 'not_started'", (topic_id,))
    conn.commit()
    conn.close()

    return {
        "id": lesson_id,
        "topic_id": topic_id,
        "course_id": topic["course_id"],
        "course_code": topic["course_code"],
        "course_title": topic["course_title"],
        "topic_title": topic["title"],
        **generated
    }

@router.get("/topic/{topic_id}/pdf")
def download_topic_pdf(topic_id: str):
    # Fetch lesson data
    lesson_data = get_topic_lesson(topic_id)
    pdf_bytes = pdf_generator.generate_topic_pdf(
        lesson=lesson_data,
        course_code=lesson_data.get("course_code", "COURSE"),
        course_title=lesson_data.get("course_title", "Medical Radiography")
    )

    clean_filename = f"{lesson_data.get('course_code', 'Topic')}_{lesson_data.get('title', 'Notes')}.pdf"
    clean_filename = "".join([c if c.isalnum() or c in " ._-" else "_" for c in clean_filename])

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"inline; filename=\"{clean_filename}\""
        }
    )


@router.get("/cram-sheets")
def list_all_cram_sheets():
    """Returns high-yield cram sheets (quick summaries + exam focus points) for Practice & CBT Cram Sheet tab."""
    conn = get_db_connection()
    rows = conn.execute("""
        SELECT gl.topic_id, gl.course_id, gl.title, gl.quick_revision_summary, gl.exam_focus_points_json,
               c.code as course_code, c.title as course_title, t.title as topic_title
        FROM generated_lessons gl
        JOIN courses c ON gl.course_id = c.id
        JOIN topics t ON gl.topic_id = t.id
        ORDER BY c.code ASC, t.sequence_order ASC
    """).fetchall()

    # Also include topics without cached lessons yet by synthesizing high-yield bullet snippets from sections
    cached_topic_ids = {r["topic_id"] for r in rows}
    other_topics = conn.execute("""
        SELECT t.id as topic_id, t.course_id, t.title, c.code as course_code, c.title as course_title
        FROM topics t
        JOIN courses c ON t.course_id = c.id
        ORDER BY c.code ASC, t.sequence_order ASC
    """).fetchall()

    sheets = []
    for r in rows:
        sheets.append({
            "topic_id": r["topic_id"],
            "course_id": r["course_id"],
            "course_code": r["course_code"],
            "course_title": r["course_title"],
            "title": r["title"],
            "quick_revision_summary": r["quick_revision_summary"],
            "exam_focus_points": json.loads(r["exam_focus_points_json"] or "[]"),
            "is_cached": True,
        })

    for t in other_topics:
        if t["topic_id"] in cached_topic_ids:
            continue
        secs = conn.execute(
            "SELECT section_title, content FROM document_sections WHERE topic_id = ? LIMIT 4",
            (t["topic_id"],),
        ).fetchall()
        focus = [f"{s['section_title'] or 'Key Point'}: {s['content'][:160].strip()}..." for s in secs if s["content"]]
        sheets.append({
            "topic_id": t["topic_id"],
            "course_id": t["course_id"],
            "course_code": t["course_code"],
            "course_title": t["course_title"],
            "title": t["title"],
            "quick_revision_summary": f"Core exam revision guide for {t['title']} ({t['course_code']}). Open this topic in Notebook to expand complete notes or review the source PDF.",
            "exam_focus_points": focus or [f"Review core definitions, clinical correlations, and mechanisms in {t['title']}."],
            "is_cached": False,
        })

    conn.close()
    return sheets

