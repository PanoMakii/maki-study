from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from app.database import get_db_connection

router = APIRouter(prefix="/api/planner", tags=["Planner"])

class RecalculatePlanRequest(BaseModel):
    exam_date: str # "YYYY-MM-DD"

@router.get("")
def get_study_plan() -> Dict[str, Any]:
    conn = get_db_connection()
    # Check if study planner items exist
    existing = conn.execute("""
        SELECT sp.*, t.title as topic_title, c.code as course_code, c.color as course_color
        FROM study_planner sp
        JOIN topics t ON sp.topic_id = t.id
        JOIN courses c ON sp.course_id = c.id
        ORDER BY sp.scheduled_date ASC
    """).fetchall()

    if existing:
        conn.close()
        return {"plan": [dict(r) for r in existing]}

    # Automatically generate an intelligent 3-week study schedule across the unstudied topics!
    topics = conn.execute("""
        SELECT t.id, t.course_id, t.title, c.code as course_code, c.color as course_color
        FROM topics t
        JOIN courses c ON t.course_id = c.id
        WHERE c.id != 'course_all'
        ORDER BY t.sequence_order ASC
    """).fetchall()

    plan = []
    today = datetime.now().date()

    for idx, t in enumerate(topics):
        day_offset = (idx % 18) # spread over first 18 days, leaving last 3 days for mock exams
        scheduled_dt = today + timedelta(days=day_offset)
        session_type = "new_topic" if (idx % 3 != 0) else "revision"
        plan_id = f"plan_{t['id']}_{idx}"

        conn.execute("""
            INSERT INTO study_planner (id, course_id, topic_id, scheduled_date, session_type, status, duration_minutes)
            VALUES (?, ?, ?, ?, ?, 'pending', 45)
        """, (plan_id, t["course_id"], t["id"], scheduled_dt.isoformat(), session_type))

        plan.append({
            "id": plan_id,
            "course_id": t["course_id"],
            "topic_id": t["id"],
            "topic_title": t["title"],
            "course_code": t["course_code"],
            "course_color": t["course_color"],
            "scheduled_date": scheduled_dt.isoformat(),
            "session_type": session_type,
            "status": "pending",
            "duration_minutes": 45
        })

    conn.commit()
    conn.close()
    return {"plan": plan, "total_sessions": len(plan)}

@router.post("/recalculate")
def recalculate_study_plan(payload: RecalculatePlanRequest) -> Dict[str, Any]:
    conn = get_db_connection()
    try:
        target_exam_date = datetime.strptime(payload.exam_date, "%Y-%m-%d").date()
    except Exception:
        target_exam_date = datetime.now().date() + timedelta(days=21)

    today = datetime.now().date()
    days_available = max(3, (target_exam_date - today).days)
    study_days = max(2, int(days_available * 0.85)) # 85% for study, 15% for mock exams

    # Fetch topics
    topics = conn.execute("""
        SELECT t.id, t.course_id, t.title, c.code as course_code, c.color as course_color
        FROM topics t
        JOIN courses c ON t.course_id = c.id
        WHERE c.id != 'course_all'
        ORDER BY t.sequence_order ASC
    """).fetchall()

    # Clear pending sessions
    conn.execute("DELETE FROM study_planner WHERE status = 'pending'")

    plan = []
    for idx, t in enumerate(topics):
        day_offset = (idx % study_days)
        scheduled_dt = today + timedelta(days=day_offset)
        session_type = "new_topic" if (idx % 4 != 0) else "revision"
        plan_id = f"plan_{t['id']}_{idx}_{int(datetime.now().timestamp())}"

        conn.execute("""
            INSERT INTO study_planner (id, course_id, topic_id, scheduled_date, session_type, status, duration_minutes)
            VALUES (?, ?, ?, ?, ?, 'pending', 45)
        """, (plan_id, t["course_id"], t["id"], scheduled_dt.isoformat(), session_type))

        plan.append({
            "id": plan_id,
            "course_id": t["course_id"],
            "topic_id": t["id"],
            "topic_title": t["title"],
            "course_code": t["course_code"],
            "course_color": t["course_color"],
            "scheduled_date": scheduled_dt.isoformat(),
            "session_type": session_type,
            "status": "pending",
            "duration_minutes": 45
        })

    conn.commit()

    all_plan = conn.execute("""
        SELECT sp.*, t.title as topic_title, c.code as course_code, c.color as course_color
        FROM study_planner sp
        JOIN topics t ON sp.topic_id = t.id
        JOIN courses c ON sp.course_id = c.id
        ORDER BY sp.scheduled_date ASC
    """).fetchall()

    conn.close()
    return {
        "success": True,
        "days_available": days_available,
        "exam_date": target_exam_date.isoformat(),
        "plan": [dict(r) for r in all_plan]
    }

@router.patch("/{plan_id}/toggle")
def toggle_plan_session(plan_id: str):
    conn = get_db_connection()
    row = conn.execute("SELECT status FROM study_planner WHERE id = ?", (plan_id,)).fetchone()
    if not row:
        conn.close()
        return {"success": False, "error": "Not found"}

    new_status = "completed" if row["status"] == "pending" else "pending"
    conn.execute("UPDATE study_planner SET status = ?, completed_at = CURRENT_TIMESTAMP WHERE id = ?", (new_status, plan_id))
    conn.commit()
    conn.close()
    return {"success": True, "plan_id": plan_id, "status": new_status}
