from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from app.database import get_db_connection

router = APIRouter(prefix="/api/courses", tags=["Courses"])

@router.get("")
def list_courses() -> List[Dict[str, Any]]:
    conn = get_db_connection()
    query = """
        SELECT 
            c.*,
            COUNT(DISTINCT t.id) as total_topics,
            COUNT(DISTINCT CASE WHEN t.status = 'studied' THEN t.id END) as studied_topics,
            COUNT(DISTINCT CASE WHEN t.status = 'mastered' THEN t.id END) as mastered_topics,
            COUNT(DISTINCT CASE WHEN t.status = 'needs_revision' THEN t.id END) as revision_topics,
            COUNT(DISTINCT d.id) as total_documents
        FROM courses c
        LEFT JOIN topics t ON c.id = t.course_id
        LEFT JOIN documents d ON c.id = d.course_id AND d.is_duplicate = 0
        GROUP BY c.id
        ORDER BY c.code ASC
    """
    rows = conn.execute(query).fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.get("/{course_id}")
def get_course_detail(course_id: str) -> Dict[str, Any]:
    conn = get_db_connection()
    course = conn.execute("SELECT * FROM courses WHERE id = ?", (course_id,)).fetchone()
    if not course:
        conn.close()
        raise HTTPException(status_code=404, detail="Course not found")

    topics = conn.execute("""
        SELECT t.*, 
               EXISTS(SELECT 1 FROM generated_lessons gl WHERE gl.topic_id = t.id) as has_lesson,
               (SELECT COUNT(*) FROM questions q WHERE q.topic_id = t.id) as question_count
        FROM topics t 
        WHERE t.course_id = ? 
        ORDER BY t.sequence_order ASC
    """, (course_id,)).fetchall()

    documents = conn.execute("""
        SELECT id, file_name, file_extension, file_size, relative_path, is_duplicate, page_or_slide_count 
        FROM documents 
        WHERE course_id = ?
        ORDER BY is_duplicate ASC, file_name ASC
    """, (course_id,)).fetchall()

    conn.close()
    return {
        **dict(course),
        "topics": [dict(t) for t in topics],
        "documents": [dict(d) for d in documents]
    }

@router.get("/documents/{doc_id}/view")
def view_document_pdf(doc_id: str):
    from fastapi.responses import FileResponse
    from app.config import settings
    conn = get_db_connection()
    doc = conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
    conn.close()

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    file_path = settings.ACADEMIC_VAULT_PATH / doc["relative_path"]
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Physical file not found in vault")

    return FileResponse(
        path=str(file_path),
        media_type="application/pdf" if doc["file_extension"].lower() == ".pdf" else "application/octet-stream",
        headers={
            "Content-Disposition": f"inline; filename=\"{doc['file_name']}\""
        }
    )
