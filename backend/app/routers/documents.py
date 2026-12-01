import os
from pathlib import Path
from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import FileResponse, RedirectResponse
from typing import Dict, Any, List, Optional
from app.database import get_db_connection
from app.config import settings

router = APIRouter(prefix="/api/documents", tags=["Academic Vault Documents"])

DRIVE_FOLDER_URL = "https://drive.google.com/drive/folders/1dJwhwoUVx5u75VPvxUPsRxoAdp3Yaw59"


def _format_doc_row(r) -> Dict[str, Any]:
    gid = r["google_drive_id"]
    ext = (r["file_extension"] or "").lower()
    return {
        "id": r["id"],
        "file_name": r["file_name"],
        "file_extension": ext,
        "file_size": r["file_size"],
        "relative_path": r["relative_path"],
        "course_id": r["course_id"],
        "course_code": r["course_code"] if "course_code" in r.keys() else None,
        "course_title": r["course_title"] if "course_title" in r.keys() else None,
        "topic_id": r["topic_id"],
        "topic_title": r["topic_title"] if "topic_title" in r.keys() else None,
        "google_drive_id": gid,
        "drive_view_url": f"https://drive.google.com/file/d/{gid}/view" if gid else None,
        "drive_preview_url": f"https://drive.google.com/file/d/{gid}/preview" if gid else None,
        "drive_download_url": f"https://drive.google.com/uc?export=download&id={gid}" if gid else None,
        "drive_folder_url": DRIVE_FOLDER_URL,
        "is_pdf": ext == ".pdf",
        "is_drive_viewable": bool(gid) and ext in {".pdf", ".docx", ".pptx", ".doc", ".ppt"},
        "stream_url": f"/api/documents/{r['id']}/pdf" if ext == ".pdf" else None,
    }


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

    query += " ORDER BY c.code, d.is_duplicate ASC, d.file_name"
    rows = conn.execute(query, params).fetchall()
    conn.close()

    seen = set()
    docs = []
    for r in rows:
        key = (r["course_id"], r["file_name"].strip().lower())
        if key in seen:
            continue
        seen.add(key)
        docs.append(_format_doc_row(r))
    return docs


@router.get("/topic/{topic_id}")
def get_documents_by_topic(topic_id: str) -> List[Dict[str, Any]]:
    conn = get_db_connection()
    rows = conn.execute("""
        SELECT d.id, d.google_drive_id, d.file_name, d.file_extension, d.file_size,
               d.relative_path, d.course_id, d.topic_id, c.code as course_code, c.title as course_title,
               t.title as topic_title
        FROM documents d
        LEFT JOIN courses c ON d.course_id = c.id
        LEFT JOIN topics t ON d.topic_id = t.id
        WHERE d.topic_id = ?
        ORDER BY d.is_duplicate ASC, d.file_size DESC
    """, (topic_id,)).fetchall()
    conn.close()

    return [_format_doc_row(r) for r in rows]


@router.get("/{document_id}/pdf")
def stream_document_pdf(document_id: str, download: bool = False):
    conn = get_db_connection()
    doc = conn.execute(
        "SELECT file_name, relative_path, file_extension, google_drive_id FROM documents WHERE id = ?",
        (document_id,),
    ).fetchone()
    conn.close()

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    gid = doc["google_drive_id"]
    file_path = settings.ACADEMIC_VAULT_PATH / doc["relative_path"]
    if file_path.exists() and (doc["file_extension"] or "").lower() == ".pdf":
        clean_filename = "".join([c if c.isalnum() or c in " ._-" else "_" for c in doc["file_name"]])
        disposition = "attachment" if download else "inline"
        return FileResponse(
            path=str(file_path),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"{disposition}; filename=\"{clean_filename}\""
            }
        )

    # On Vercel/serverless or for non-PDF Office files, stream/download directly from Google Drive
    if gid:
        target_url = (
            f"https://drive.google.com/uc?export=download&id={gid}"
            if download
            else f"https://drive.google.com/file/d/{gid}/preview"
        )
        return RedirectResponse(url=target_url)

    raise HTTPException(status_code=404, detail=f"File not found on disk at {file_path}")


@router.get("/{document_id}/text")
def get_document_text_for_tts(document_id: str) -> Dict[str, Any]:
    """Returns structured extracted text chunks for Text-to-Speech narration of PDFs, slides, and DOCX files."""
    conn = get_db_connection()
    doc = conn.execute(
        "SELECT id, file_name, file_extension, topic_id, course_id FROM documents WHERE id = ?",
        (document_id,),
    ).fetchone()
    if not doc:
        conn.close()
        raise HTTPException(status_code=404, detail="Document not found")

    sections = conn.execute(
        """
        SELECT section_title, page_number, slide_number, content
        FROM document_sections
        WHERE document_id = ?
        ORDER BY COALESCE(page_number, 0), COALESCE(slide_number, 0), id
        LIMIT 120
        """,
        (document_id,),
    ).fetchall()

    # Fallback to topic sections or cached lesson if doc itself was cloud-only (>20MB textbook)
    if not sections and doc["topic_id"]:
        sections = conn.execute(
            """
            SELECT section_title, page_number, slide_number, content
            FROM document_sections
            WHERE topic_id = ?
            ORDER BY COALESCE(page_number, 0), COALESCE(slide_number, 0), id
            LIMIT 80
            """,
            (doc["topic_id"],),
        ).fetchall()

    lesson = None
    if not sections and doc["topic_id"]:
        lesson = conn.execute(
            "SELECT title, introduction, foundation_concepts, quick_revision_summary, detailed_notes_markdown FROM generated_lessons WHERE topic_id = ?",
            (doc["topic_id"],),
        ).fetchone()

    conn.close()

    chunks: List[Dict[str, Any]] = []
    for idx, s in enumerate(sections, 1):
        label = s["section_title"] or (
            f"Slide {s['slide_number']}" if s["slide_number"] else f"Page {s['page_number']}" if s["page_number"] else f"Section {idx}"
        )
        txt = (s["content"] or "").strip()
        if txt:
            chunks.append({"label": label, "text": txt})

    if not chunks and lesson:
        for label, txt in [
            ("Introduction", lesson["introduction"]),
            ("Foundation Concepts", lesson["foundation_concepts"]),
            ("Quick Revision Summary", lesson["quick_revision_summary"]),
            ("Study Notes", lesson["detailed_notes_markdown"]),
        ]:
            if txt:
                chunks.append({"label": label, "text": txt.replace("#", "").replace("*", "")})

    if not chunks:
        chunks.append({
            "label": doc["file_name"],
            "text": f"Opened {doc['file_name']}. This large textbook is streamed live from Google Drive. Use the topic notes or cram sheets to study its extracted summaries aloud.",
        })

    return {
        "document_id": doc["id"],
        "file_name": doc["file_name"],
        "file_extension": doc["file_extension"],
        "chunks": chunks,
        "total_chunks": len(chunks),
    }
