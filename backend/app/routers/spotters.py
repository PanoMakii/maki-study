import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from app.database import get_db_connection

router = APIRouter(prefix="/api/spotters", tags=["Practical Spotter Stations"])

class SpotterSubmitRequest(BaseModel):
    station_answers: List[Dict[str, Any]] # [{"diagram_id": str, "user_answer": str}]

@router.get("")
def get_spotter_stations(limit: int = 10) -> Dict[str, Any]:
    conn = get_db_connection()
    # Fetch random diagrams across Anatomy, Physiology, Embryology, and Radiography
    rows = conn.execute("""
        SELECT d.*, c.code as course_code, c.title as course_title, c.color as course_color
        FROM diagrams d
        JOIN courses c ON d.course_id = c.id
        ORDER BY RANDOM()
        LIMIT ?
    """, (limit,)).fetchall()

    if not rows:
        conn.close()
        return {"stations": [], "total": 0}

    # Fetch some plausible distractors from other diagram titles
    all_titles = [r[0] for r in conn.execute("SELECT title FROM diagrams").fetchall()]
    conn.close()

    stations = []
    for idx, r in enumerate(rows):
        correct_title = r["title"]
        # Generate 4 options (correct + 3 random distractors)
        distractors = [t for t in all_titles if t != correct_title][:3]
        while len(distractors) < 3 and all_titles:
            distractors.append(all_titles[len(distractors) % len(all_titles)])

        options = [correct_title] + distractors[:3]
        import random
        random.seed(idx) # deterministic shuffle per station index
        random.shuffle(options)

        stations.append({
            "station_number": idx + 1,
            "diagram_id": r["id"],
            "course_id": r["course_id"],
            "course_code": r["course_code"],
            "course_title": r["course_title"],
            "course_color": r["course_color"],
            "image_url": r["file_path"],
            "diagram_type": r["diagram_type"],
            "prompt": f"Station {idx + 1}: Identify the anatomical landmark, physiological mechanism, or clinical projection shown in the diagram.",
            "options": options,
            "correct_answer": correct_title,
            "clinical_significance": r["caption"],
            "source_reference": r["source_reference"]
        })

    return {
        "title": "Clinical Radiography & Anatomy Spotter Bell-Ringer",
        "station_duration_seconds": 60,
        "total_stations": len(stations),
        "stations": stations
    }

@router.post("/submit")
def submit_spotter_exam(payload: SpotterSubmitRequest) -> Dict[str, Any]:
    conn = get_db_connection()
    score = 0
    total = len(payload.station_answers)
    results = []

    for ans in payload.station_answers:
        diag_id = ans.get("diagram_id")
        user_val = str(ans.get("user_answer", "")).strip().lower()

        diag = conn.execute("""
            SELECT d.*, c.code as course_code FROM diagrams d JOIN courses c ON d.course_id = c.id WHERE d.id = ?
        """, (diag_id,)).fetchone()

        if not diag:
            continue

        correct_title = diag["title"]
        is_corr = user_val == correct_title.strip().lower()

        if is_corr:
            score += 1

        results.append({
            "diagram_id": diag_id,
            "title": correct_title,
            "course_code": diag["course_code"],
            "image_url": diag["file_path"],
            "user_answer": ans.get("user_answer", ""),
            "correct_answer": correct_title,
            "is_correct": is_corr,
            "clinical_significance": diag["caption"]
        })

    conn.close()
    percentage = round((score / max(1, total)) * 100, 1)

    if percentage >= 70.0:
        grade_classification = "Distinction (First Class Standard)"
    elif percentage >= 60.0:
        grade_classification = "Credit (Upper Division)"
    elif percentage >= 50.0:
        grade_classification = "Pass"
    else:
        grade_classification = "Fail / Referral"

    return {
        "score": score,
        "total_stations": total,
        "percentage": percentage,
        "passed": percentage >= 50.0,
        "grade_classification": grade_classification,
        "results": results
    }
