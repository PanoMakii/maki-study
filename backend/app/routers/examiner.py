from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from app.database import get_db_connection
from app.services.examiner_service import examiner_service

router = APIRouter(prefix="/api/examiner", tags=["Oral Examiner"])

class StartOralRequest(BaseModel):
    topic_id: str

class TurnOralRequest(BaseModel):
    topic_id: str
    student_answer: str
    dialogue_history: List[Dict[str, str]]

@router.post("/start")
def start_oral_exam(payload: StartOralRequest, x_gemini_key: Optional[str] = Header(default="")) -> Dict[str, Any]:
    conn = get_db_connection()
    topic = conn.execute("""
        SELECT t.*, c.code as course_code, c.title as course_title
        FROM topics t JOIN courses c ON t.course_id = c.id
        WHERE t.id = ?
    """, (payload.topic_id,)).fetchone()

    if not topic:
        conn.close()
        raise HTTPException(status_code=404, detail="Topic not found")

    sections = conn.execute("SELECT content FROM document_sections WHERE topic_id = ? LIMIT 15", (payload.topic_id,)).fetchall()
    conn.close()

    context = "\n".join([s["content"] for s in sections]) or topic["title"]
    result = examiner_service.start_oral_exam(topic["course_code"], topic["title"], context, custom_api_key=x_gemini_key or "")
    return {
        "topic_id": payload.topic_id,
        "course_code": topic["course_code"],
        "topic_title": topic["title"],
        **result
    }

@router.post("/turn")
def submit_oral_turn(payload: TurnOralRequest, x_gemini_key: Optional[str] = Header(default="")) -> Dict[str, Any]:
    conn = get_db_connection()
    topic = conn.execute("""
        SELECT t.*, c.code as course_code
        FROM topics t JOIN courses c ON t.course_id = c.id
        WHERE t.id = ?
    """, (payload.topic_id,)).fetchone()

    if not topic:
        conn.close()
        raise HTTPException(status_code=404, detail="Topic not found")

    sections = conn.execute("SELECT content FROM document_sections WHERE topic_id = ? LIMIT 15", (payload.topic_id,)).fetchall()
    conn.close()

    context = "\n".join([s["content"] for s in sections]) or topic["title"]
    result = examiner_service.process_oral_turn(
        course_code=topic["course_code"],
        topic_title=topic["title"],
        dialogue_history=payload.dialogue_history,
        student_answer=payload.student_answer,
        context=context,
        custom_api_key=x_gemini_key or ""
    )
    return result
