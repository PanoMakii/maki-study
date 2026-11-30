from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from app.database import get_db_connection

router = APIRouter(prefix="/api/notes", tags=["Notes & Bookmarks"])

class NotePayload(BaseModel):
    topic_id: str
    user_note: Optional[str] = None
    highlight_color: Optional[str] = None
    highlighted_text: Optional[str] = None
    bookmark: Optional[bool] = None

@router.get("/topic/{topic_id}")
def get_topic_notes(topic_id: str) -> List[Dict[str, Any]]:
    conn = get_db_connection()
    notes = conn.execute("""
        SELECT * FROM personal_notes WHERE topic_id = ? ORDER BY updated_at DESC
    """, (topic_id,)).fetchall()
    conn.close()
    return [dict(n) for n in notes]

@router.post("")
def save_note(payload: NotePayload) -> Dict[str, Any]:
    conn = get_db_connection()
    note_id = f"note_{payload.topic_id}"
    
    conn.execute("""
        INSERT INTO personal_notes (id, topic_id, user_note, highlight_color, highlighted_text, bookmark, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(id) DO UPDATE SET
            user_note = coalesce(excluded.user_note, personal_notes.user_note),
            highlight_color = coalesce(excluded.highlight_color, personal_notes.highlight_color),
            highlighted_text = coalesce(excluded.highlighted_text, personal_notes.highlighted_text),
            bookmark = coalesce(excluded.bookmark, personal_notes.bookmark),
            updated_at = CURRENT_TIMESTAMP
    """, (note_id, payload.topic_id, payload.user_note, payload.highlight_color, payload.highlighted_text, 1 if payload.bookmark else 0))
    
    conn.commit()
    conn.close()
    return {"success": True, "note_id": note_id}
