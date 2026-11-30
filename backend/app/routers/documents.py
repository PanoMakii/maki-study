import os
from pathlib import Path
from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import FileResponse
from typing import Dict, Any, List, Optional
from app.database import get_db_connection
from app.config import settings

router = APIRouter(prefix="/api/documents", tags=["Academic Vault Documents"])

@router.get("")
def list_documents(course_id: Optional[str] = None, file_type: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_db_connection()
    query = """
        SELECT d.id, d.google_drive_id, d.file_name, d.file_extension, d.file_size,
               d.relative_path, d.course_id, d.topic_id, c.code as course_code, c.title as course_title,
               t.title as topic_title
        FROM documents d
        LEFT JOIN courses c ON d.course_id = c.id
        LEFT JOIN topics t ON d.topic_id = t.id
        WHERE 1=1
    """
    params = []
    if course_id and course_id != 'all':
        query += " AND d.course_id = ?"
        params.append(course_id)
    if file_type:
        query += " AND d.file_extension = ?"
        params.append(file_type if file_type.startswith('.') else f".{file_type}")
        
    query += " ORDER BY c.code, d.file_name"
    rows = conn.execute(query, params).fetchall()
    conn.close()

    docs = []
    for r in rows:
        gid = r["google_drive_id"]
        docs.append({
            "id": r["id"],
            "file_name": r["file_name"],
            "file_extension": r["file_extension"],
            "file_size": r["file_size"],
            "course_id": r["course_id"],
            "course_code": r["course_code"],
            "course_title": r["course_title"],
            "topic_id": r["topic_id"],
            "topic_title": r["topic_title"],
            "google_drive_id": gid,
            "drive_view_url": f"https://drive.google.com/file/d/{gid}/view" if gid else None,
            "drive_preview_url": f"https://drive.google.com/file/d/{gid}/preview" if gid else None,
            "is_pdf": r["file_extension"] == ".pdf",
            "stream_url": f"/api/documents/{r['id']}/pdf" if r["file_extension"] == ".pdf" else None
        })
    return docs

@router.get("/topic/{topic_id}")
def get_documents_by_topic(topic_id: str) -> List[Dict[str, Any]]:
    conn = get_db_connection()
    rows = conn.execute("""
        SELECT d.id, d.google_drive_id, d.file_name, d.file_extension, d.file_size,
               d.relative_path, d.course_id, d.topic_id
        FROM documents d
        WHERE d.topic_id = ?
    """, (topic_id,)).fetchall()
    conn.close()

    docs = []
    for r in rows:
        gid = r["google_drive_id"]
        docs.append({
            "id": r["id"],
            "file_name": r["file_name"],
            "file_extension": r["file_extension"],
            "file_size": r["file_size"],
            "google_drive_id": gid,
            "drive_view_url": f"https://drive.google.com/file/d/{gid}/view" if gid else None,
            "drive_preview_url": f"https://drive.google.com/file/d/{gid}/preview" if gid else None,
            "is_pdf": r["file_extension"] == ".pdf",
            "stream_url": f"/api/documents/{r['id']}/pdf" if r["file_extension"] == ".pdf" else None
        })
    return docs

@router.get("/{document_id}/pdf")
def stream_document_pdf(document_id: str):
    conn = get_db_connection()
    doc = conn.execute("SELECT file_name, relative_path, file_extension FROM documents WHERE id = ?", (document_id,)).fetchone()
    conn.close()

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    file_path = settings.ACADEMIC_VAULT_PATH / doc["relative_path"]
    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"File not found on disk at {file_path}")

    clean_filename = "".join([c if c.isalnum() or c in " ._-" else "_" for c in doc["file_name"]])
    return FileResponse(
        path=str(file_path),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"inline; filename=\"{clean_filename}\""
        }
    )
