from fastapi import APIRouter
from typing import List, Dict, Any
from app.database import get_db_connection

router = APIRouter(prefix="/api/mistakes", tags=["Mistakes"])

@router.get("")
def list_mistakes() -> List[Dict[str, Any]]:
    conn = get_db_connection()
    query = """
        SELECT m.*,
               q.question_text,
               q.question_type,
               q.options_json,
               COALESCE(t.title, 'General Topic') as topic_title,
               COALESCE(c.code, 'COURSE') as course_code
        FROM my_mistakes m
        LEFT JOIN questions q ON m.question_id = q.id
        LEFT JOIN topics t ON m.topic_id = t.id
        LEFT JOIN courses c ON m.course_id = c.id
        ORDER BY m.is_resolved ASC, m.mistake_count DESC, m.last_attempted_at DESC
    """
    rows = conn.execute(query).fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.post("/{mistake_id}/resolve")
def resolve_mistake(mistake_id: str):
    conn = get_db_connection()
    conn.execute("UPDATE my_mistakes SET is_resolved = 1 WHERE id = ?", (mistake_id,))
    conn.commit()
    conn.close()
    return {"success": True, "mistake_id": mistake_id, "is_resolved": True}

@router.post("/{mistake_id}/unresolve")
def unresolve_mistake(mistake_id: str):
    conn = get_db_connection()
    conn.execute("UPDATE my_mistakes SET is_resolved = 0 WHERE id = ?", (mistake_id,))
    conn.commit()
    conn.close()
    return {"success": True, "mistake_id": mistake_id, "is_resolved": False}
