import hashlib
import hmac
import json
import time
from typing import Any, Dict, Optional

import httpx
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel

from app.config import settings
from app.database import get_db_connection

router = APIRouter(prefix="/api/auth", tags=["Google Auth & Progress Sync"])


class GoogleLoginRequest(BaseModel):
    credential: Optional[str] = None
    email: Optional[str] = None
    name: Optional[str] = None
    picture: Optional[str] = None


class ProgressSyncRequest(BaseModel):
    progress: Optional[Dict[str, Any]] = None


def _sign_token(user_id: str, email: str) -> str:
    payload = f"{user_id}|{email}|{int(time.time())}"
    sig = hmac.new(settings.AUTH_SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return f"{payload}|{sig}"


def _verify_session_token(authorization: Optional[str]) -> Optional[Dict[str, str]]:
    if not authorization:
        return None
    token = authorization.replace("Bearer ", "").strip()
    parts = token.split("|")
    if len(parts) != 4:
        return None
    user_id, email, ts, sig = parts
    expected = hmac.new(settings.AUTH_SECRET.encode(), f"{user_id}|{email}|{ts}".encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    return {"user_id": user_id, "email": email}


def _collect_db_progress() -> Dict[str, Any]:
    conn = get_db_connection()
    topics = [
        dict(r)
        for r in conn.execute("SELECT id, status, mastery_score, last_studied_at FROM topics WHERE status != 'not_started' OR mastery_score > 0").fetchall()
    ]
    mistakes = [
        dict(r)
        for r in conn.execute("SELECT id, question_id, topic_id, course_id, user_last_answer, correct_answer, explanation, mistake_count, is_resolved FROM my_mistakes").fetchall()
    ]
    exams = [
        dict(r)
        for r in conn.execute("SELECT id, course_id, title, duration_minutes, total_questions, score, percentage, passed, weak_topics_json, completed_at FROM exam_attempts ORDER BY completed_at DESC LIMIT 50").fetchall()
    ]
    planner = [
        dict(r)
        for r in conn.execute("SELECT id, status, scheduled_date FROM study_planner WHERE status != 'pending'").fetchall()
    ]
    notes = [
        dict(r)
        for r in conn.execute("SELECT id, topic_id, user_note, bookmark FROM personal_notes").fetchall()
    ]
    flashcards = []
    try:
        flashcards = [
            dict(r)
            for r in conn.execute("SELECT id, box, next_review_at, review_count FROM flashcards WHERE box > 1 OR review_count > 0").fetchall()
        ]
    except Exception:
        pass
    conn.close()
    return {
        "topics": topics,
        "mistakes": mistakes,
        "exams": exams,
        "planner": planner,
        "notes": notes,
        "flashcards": flashcards,
        "synced_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }


def _apply_progress_to_db(progress: Dict[str, Any]) -> None:
    if not progress:
        return
    conn = get_db_connection()
    for t in progress.get("topics", []):
        conn.execute(
            "UPDATE topics SET status = ?, mastery_score = ?, last_studied_at = ? WHERE id = ?",
            (t.get("status", "not_started"), t.get("mastery_score", 0.0), t.get("last_studied_at"), t.get("id")),
        )
    for m in progress.get("mistakes", []):
        conn.execute(
            """
            INSERT INTO my_mistakes (id, question_id, topic_id, course_id, user_last_answer, correct_answer, explanation, mistake_count, is_resolved)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(question_id) DO UPDATE SET
                user_last_answer = excluded.user_last_answer,
                mistake_count = MAX(my_mistakes.mistake_count, excluded.mistake_count),
                is_resolved = excluded.is_resolved
            """,
            (
                m["id"], m["question_id"], m["topic_id"], m["course_id"],
                m.get("user_last_answer", ""), m.get("correct_answer", ""), m.get("explanation", ""),
                m.get("mistake_count", 1), 1 if m.get("is_resolved") else 0,
            ),
        )
    for p in progress.get("planner", []):
        conn.execute(
            "UPDATE study_planner SET status = ?, scheduled_date = ? WHERE id = ?",
            (p.get("status", "pending"), p.get("scheduled_date"), p.get("id")),
        )
    for n in progress.get("notes", []):
        conn.execute(
            """
            INSERT INTO personal_notes (id, topic_id, user_note, bookmark)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET user_note = excluded.user_note, bookmark = excluded.bookmark
            """,
            (n["id"], n["topic_id"], n.get("user_note", ""), 1 if n.get("bookmark") else 0),
        )
    for fc in progress.get("flashcards", []):
        try:
            conn.execute(
                "UPDATE flashcards SET box = ?, next_review_at = ?, review_count = ? WHERE id = ?",
                (fc.get("box", 1), fc.get("next_review_at"), fc.get("review_count", 0), fc.get("id")),
            )
        except Exception:
            pass
    conn.commit()
    conn.close()


@router.get("/config")
def get_auth_config():
    return {
        "google_client_id": settings.GOOGLE_CLIENT_ID,
        "google_oauth_enabled": bool(settings.GOOGLE_CLIENT_ID),
    }


@router.post("/google")
def google_sign_in(payload: GoogleLoginRequest):
    user_id = None
    email = None
    name = payload.name or "MAKI Student"
    picture = payload.picture or ""
    provider = "google"

    if payload.credential:
        try:
            resp = httpx.get(
                "https://oauth2.googleapis.com/tokeninfo",
                params={"id_token": payload.credential},
                timeout=8.0,
            )
            if resp.status_code != 200:
                raise HTTPException(status_code=401, detail="Invalid Google ID token")
            info = resp.json()
            if settings.GOOGLE_CLIENT_ID and info.get("aud") != settings.GOOGLE_CLIENT_ID:
                raise HTTPException(status_code=401, detail="Google token client ID mismatch")
            user_id = f"google_{info['sub']}"
            email = info.get("email")
            name = info.get("name") or name
            picture = info.get("picture") or picture
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=401, detail=f"Google verification error: {e}")
    elif payload.email and "@" in payload.email:
        email = payload.email.strip().lower()
        user_id = f"profile_{hashlib.sha256(email.encode()).hexdigest()[:16]}"
        provider = "google_profile"
    else:
        raise HTTPException(status_code=400, detail="Provide a valid Google credential or email")

    conn = get_db_connection()
    conn.execute(
        """
        INSERT INTO users (id, email, name, picture, auth_provider, last_login_at)
        VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(email) DO UPDATE SET
            name = excluded.name,
            picture = CASE WHEN excluded.picture != '' THEN excluded.picture ELSE users.picture END,
            last_login_at = CURRENT_TIMESTAMP
        """,
        (user_id, email, name, picture, provider),
    )
    user_row = conn.execute("SELECT id, email, name, picture, auth_provider FROM users WHERE email = ?", (email,)).fetchone()
    user_id = user_row["id"]

    saved_row = conn.execute("SELECT progress_json, updated_at FROM user_progress WHERE user_id = ?", (user_id,)).fetchone()
    conn.commit()
    conn.close()

    if saved_row:
        saved_progress = json.loads(saved_row["progress_json"])
        _apply_progress_to_db(saved_progress)
    else:
        saved_progress = _collect_db_progress()
        conn = get_db_connection()
        conn.execute(
            "INSERT OR REPLACE INTO user_progress (user_id, progress_json, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP)",
            (user_id, json.dumps(saved_progress)),
        )
        conn.commit()
        conn.close()

    token = _sign_token(user_id, email)
    return {
        "token": token,
        "user": dict(user_row),
        "progress": saved_progress,
    }


@router.get("/progress")
def get_saved_progress(authorization: Optional[str] = Header(default=None)):
    session = _verify_session_token(authorization)
    if not session:
        raise HTTPException(status_code=401, detail="Not signed in")

    conn = get_db_connection()
    row = conn.execute("SELECT progress_json, updated_at FROM user_progress WHERE user_id = ?", (session["user_id"],)).fetchone()
    conn.close()
    if not row:
        return {"progress": _collect_db_progress()}
    return {"progress": json.loads(row["progress_json"]), "updated_at": row["updated_at"]}


@router.post("/progress")
def save_user_progress(payload: ProgressSyncRequest, authorization: Optional[str] = Header(default=None)):
    session = _verify_session_token(authorization)
    if not session:
        raise HTTPException(status_code=401, detail="Not signed in")

    snapshot = payload.progress if payload.progress else _collect_db_progress()
    if payload.progress:
        _apply_progress_to_db(payload.progress)

    conn = get_db_connection()
    conn.execute(
        """
        INSERT INTO user_progress (user_id, progress_json, updated_at)
        VALUES (?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(user_id) DO UPDATE SET
            progress_json = excluded.progress_json,
            updated_at = CURRENT_TIMESTAMP
        """,
        (session["user_id"], json.dumps(snapshot)),
    )
    conn.commit()
    conn.close()
    return {"success": True, "synced_at": snapshot.get("synced_at")}
