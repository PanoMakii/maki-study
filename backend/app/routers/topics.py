from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from app.database import get_db_connection

router = APIRouter(prefix="/api/topics", tags=["Topics"])

class TopicStatusUpdate(BaseModel):
    status: str # not_started, currently_studying, studied, needs_revision, mastered

@router.get("/{topic_id}")
def get_topic_detail(topic_id: str) -> Dict[str, Any]:
    conn = get_db_connection()
    topic = conn.execute("""
        SELECT t.*, c.code as course_code, c.title as course_title, c.color as course_color
        FROM topics t
        JOIN courses c ON t.course_id = c.id
        WHERE t.id = ?
    """, (topic_id,)).fetchone()

    if not topic:
        conn.close()
        raise HTTPException(status_code=404, detail="Topic not found")

    sections = conn.execute("""
        SELECT id, section_title, page_number, slide_number, content, content_type, heading_level, image_references_json
        FROM document_sections
        WHERE topic_id = ?
        ORDER BY id ASC
    """, (topic_id,)).fetchall()

    lesson = conn.execute("""
        SELECT * FROM generated_lessons WHERE topic_id = ?
    """, (topic_id,)).fetchone()

    questions_count = conn.execute("SELECT COUNT(*) as count FROM questions WHERE topic_id = ?", (topic_id,)).fetchone()["count"]

    conn.close()
    return {
        **dict(topic),
        "has_lesson": lesson is not None,
        "lesson_id": lesson["id"] if lesson else None,
        "question_count": questions_count,
        "sections": [dict(s) for s in sections]
    }

@router.patch("/{topic_id}/status")
def update_topic_status(topic_id: str, payload: TopicStatusUpdate):
    if payload.status not in ['not_started', 'currently_studying', 'studied', 'needs_revision', 'mastered']:
        raise HTTPException(status_code=400, detail="Invalid status value")

    conn = get_db_connection()
    conn.execute("""
        UPDATE topics 
        SET status = ?, last_studied_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (payload.status, topic_id))
    conn.commit()
    conn.close()
    return {"success": True, "topic_id": topic_id, "status": payload.status}
