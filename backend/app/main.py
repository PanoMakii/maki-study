import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import init_database
from app.routers import courses, topics, lessons, quizzes, mistakes, planner, examiner, exams, notes, diagrams, search, flashcards, spotters, analytics, documents, auth

# Ensure database is created on startup
init_database()

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    description="Personal Academic Notebook & Examination Preparation System for Medical Radiography."
)

# CORS configuration for local React frontend & mobile access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all local origins (laptop + local-network phone)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files for extracted images
if settings.EXTRACTED_IMAGES_PATH.exists():
    app.mount("/static/extracted_images", StaticFiles(directory=str(settings.EXTRACTED_IMAGES_PATH)), name="extracted_images")

# Mount Routers
app.include_router(courses.router)
app.include_router(topics.router)
app.include_router(lessons.router)
app.include_router(quizzes.router)
app.include_router(mistakes.router)
app.include_router(planner.router)
app.include_router(examiner.router)
app.include_router(exams.router)
app.include_router(notes.router)
app.include_router(diagrams.router)
app.include_router(search.router)
app.include_router(flashcards.router)
app.include_router(spotters.router)
app.include_router(analytics.router)
app.include_router(documents.router)
app.include_router(auth.router)

# Mount Frontend Dist if built
FRONTEND_DIST = settings.DATA_DIR.parent / "frontend" / "dist"
if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIST / "assets")), name="assets")

    @app.get("/")
    def serve_frontend():
        from fastapi.responses import FileResponse
        return FileResponse(str(FRONTEND_DIST / "index.html"))

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "project": settings.PROJECT_NAME,
        "version": settings.PROJECT_VERSION,
        "environment": settings.ENVIRONMENT,
        "gemini_configured": bool(settings.GEMINI_API_KEY)
    }

@app.get("/api/dashboard")
def get_dashboard_summary():
    from app.database import get_db_connection
    conn = get_db_connection()
    
    total_courses = conn.execute("SELECT COUNT(*) as c FROM courses").fetchone()["c"]
    total_topics = conn.execute("SELECT COUNT(*) as c FROM topics").fetchone()["c"]
    studied_topics = conn.execute("SELECT COUNT(*) as c FROM topics WHERE status IN ('studied', 'mastered')").fetchone()["c"]
    mastered_topics = conn.execute("SELECT COUNT(*) as c FROM topics WHERE status = 'mastered'").fetchone()["c"]
    revision_topics = conn.execute("SELECT COUNT(*) as c FROM topics WHERE status = 'needs_revision'").fetchone()["c"]
    total_questions = conn.execute("SELECT COUNT(*) as c FROM questions").fetchone()["c"]
    total_mistakes = conn.execute("SELECT COUNT(*) as c FROM my_mistakes WHERE is_resolved = 0").fetchone()["c"]
    
    recent_topics = conn.execute("""
        SELECT t.id, t.title, t.status, t.mastery_score, c.code as course_code, c.color as course_color
        FROM topics t JOIN courses c ON t.course_id = c.id
        ORDER BY t.last_studied_at DESC, t.id ASC LIMIT 5
    """).fetchall()

    conn.close()

    return {
        "total_courses": total_courses,
        "total_topics": total_topics,
        "studied_topics": studied_topics,
        "mastered_topics": mastered_topics,
        "revision_topics": revision_topics,
        "total_questions": total_questions,
        "unresolved_mistakes": total_mistakes,
        "recent_topics": [dict(r) for r in recent_topics]
    }
