from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from app.database import get_db_connection

router = APIRouter(prefix="/api/flashcards", tags=["Flashcards"])

class ReviewRequest(BaseModel):
    rating: str # "again" | "hard" | "good" | "easy"

@router.get("")
def get_flashcards(
    course_id: Optional[str] = None,
    box: Optional[int] = None,
    due_only: bool = False,
    limit: int = 60
) -> List[Dict[str, Any]]:
    conn = get_db_connection()
    query = """
        SELECT f.*, r.box, r.interval_days, r.repetitions, r.next_review_at,
               c.code as course_code, c.color as course_color, t.title as topic_title
        FROM flashcards f
        LEFT JOIN flashcard_reviews r ON f.id = r.flashcard_id
        JOIN courses c ON f.course_id = c.id
        LEFT JOIN topics t ON f.topic_id = t.id
        WHERE 1=1
    """
    params = []

    if course_id and course_id != "all":
        query += " AND f.course_id = ?"
        params.append(course_id)

    if box is not None:
        query += " AND r.box = ?"
        params.append(box)

    if due_only:
        now_str = datetime.now().isoformat()
        query += " AND (r.next_review_at IS NULL OR r.next_review_at <= ?)"
        params.append(now_str)

    query += " ORDER BY r.box ASC, r.next_review_at ASC LIMIT ?"
    params.append(limit)

    rows = conn.execute(query, tuple(params)).fetchall()
    conn.close()

    cards = []
    for r in rows:
        cards.append({
            "id": r["id"],
            "course_id": r["course_id"],
            "topic_id": r["topic_id"],
            "course_code": r["course_code"],
            "course_color": r["course_color"],
            "topic_title": r["topic_title"] or "Core Discipline",
            "front_term": r["front_term"],
            "back_definition": r["back_definition"],
            "mnemonic_hint": r["mnemonic_hint"],
            "source_reference": r["source_reference"],
            "box": r["box"] or 1,
            "interval_days": r["interval_days"] or 1,
            "repetitions": r["repetitions"] or 0,
            "next_review_at": r["next_review_at"]
        })

    return cards

@router.post("/{card_id}/review")
def review_flashcard(card_id: str, payload: ReviewRequest) -> Dict[str, Any]:
    rating = payload.rating.lower()
    if rating not in ["again", "hard", "good", "easy"]:
        raise HTTPException(status_code=400, detail="Invalid rating")

    conn = get_db_connection()
    row = conn.execute("SELECT * FROM flashcard_reviews WHERE flashcard_id = ?", (card_id,)).fetchone()
    
    current_box = row["box"] if row else 1
    current_interval = row["interval_days"] if row else 1
    reps = (row["repetitions"] if row else 0) + 1

    now = datetime.now()
    if rating == "again":
        new_box = 1
        new_interval = 1
    elif rating == "hard":
        new_box = current_box
        new_interval = max(1, int(current_interval * 1.2))
    elif rating == "good":
        new_box = min(5, current_box + 1)
        new_interval = max(2, int(current_interval * 2.0))
    else: # easy
        new_box = min(5, current_box + 1)
        new_interval = max(4, int(current_interval * 2.5))

    next_review = (now + timedelta(days=new_interval)).isoformat()

    conn.execute("""
        INSERT INTO flashcard_reviews (id, flashcard_id, box, interval_days, repetitions, last_reviewed_at, next_review_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(flashcard_id) DO UPDATE SET
            box = excluded.box,
            interval_days = excluded.interval_days,
            repetitions = excluded.repetitions,
            last_reviewed_at = excluded.last_reviewed_at,
            next_review_at = excluded.next_review_at
    """, (f"rev_{card_id}", card_id, new_box, new_interval, reps, now.isoformat(), next_review))

    conn.commit()
    conn.close()

    return {
        "success": True,
        "card_id": card_id,
        "rating": rating,
        "box": new_box,
        "interval_days": new_interval,
        "repetitions": reps,
        "next_review_at": next_review
    }

@router.get("/stats")
def get_flashcard_stats() -> Dict[str, Any]:
    conn = get_db_connection()
    total = conn.execute("SELECT count(*) FROM flashcards").fetchone()[0]

    box_counts = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    rows = conn.execute("SELECT box, count(*) FROM flashcard_reviews GROUP BY box").fetchall()
    for b, cnt in rows:
        if b in box_counts:
            box_counts[b] = cnt

    now_str = datetime.now().isoformat()
    due_count = conn.execute("""
        SELECT count(*) FROM flashcard_reviews WHERE next_review_at IS NULL OR next_review_at <= ?
    """, (now_str,)).fetchone()[0]

    conn.close()

    return {
        "total_cards": total,
        "due_today": due_count,
        "box_counts": box_counts
    }
