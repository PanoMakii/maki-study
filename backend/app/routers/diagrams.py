import json
from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any, Optional
from app.database import get_db_connection

router = APIRouter(prefix="/api/diagrams", tags=["Diagrams & Visual Atlas"])

@router.get("")
def get_diagrams(
    course_id: Optional[str] = None,
    topic_id: Optional[str] = None,
    diagram_type: Optional[str] = None,
    limit: int = 50
) -> List[Dict[str, Any]]:
    conn = get_db_connection()
    query = """
        SELECT d.*, c.code as course_code, c.title as course_title, c.color as course_color, t.title as topic_title
        FROM diagrams d
        JOIN courses c ON d.course_id = c.id
        LEFT JOIN topics t ON d.topic_id = t.id
        WHERE 1=1
    """
    params = []

    if course_id and course_id != "all":
        query += " AND d.course_id = ?"
        params.append(course_id)

    if topic_id:
        query += " AND d.topic_id = ?"
        params.append(topic_id)

    if diagram_type:
        query += " AND d.diagram_type = ?"
        params.append(diagram_type)

    query += " ORDER BY d.created_at DESC LIMIT ?"
    params.append(limit)

    rows = conn.execute(query, tuple(params)).fetchall()
    conn.close()

    diagrams = []
    for r in rows:
        diagrams.append({
            "id": r["id"],
            "topic_id": r["topic_id"],
            "course_id": r["course_id"],
            "course_code": r["course_code"],
            "course_title": r["course_title"],
            "course_color": r["course_color"],
            "topic_title": r["topic_title"] or "Core Anatomy & Physiology",
            "title": r["title"],
            "caption": r["caption"],
            "file_path": r["file_path"],
            "diagram_type": r["diagram_type"],
            "source_reference": r["source_reference"]
        })

    return diagrams

@router.get("/{diagram_id}")
def get_diagram_detail(diagram_id: str) -> Dict[str, Any]:
    conn = get_db_connection()
    row = conn.execute("""
        SELECT d.*, c.code as course_code, c.title as course_title, c.color as course_color, t.title as topic_title
        FROM diagrams d
        JOIN courses c ON d.course_id = c.id
        LEFT JOIN topics t ON d.topic_id = t.id
        WHERE d.id = ?
    """, (diagram_id,)).fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Diagram not found")

    return {
        "id": row["id"],
        "topic_id": row["topic_id"],
        "course_id": row["course_id"],
        "course_code": row["course_code"],
        "course_title": row["course_title"],
        "course_color": row["course_color"],
        "topic_title": row["topic_title"] or "Core Radiography",
        "title": row["title"],
        "caption": row["caption"],
        "file_path": row["file_path"],
        "diagram_type": row["diagram_type"],
        "source_reference": row["source_reference"]
    }
