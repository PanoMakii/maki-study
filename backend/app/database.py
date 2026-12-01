import sqlite3
import json
import sys
from pathlib import Path
from typing import Optional, Any

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.config import settings

def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(settings.DATABASE_PATH), timeout=20.0)
    conn.row_factory = sqlite3.Row
    # Enable WAL mode for high performance and concurrent reads/writes
    try:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        conn.execute("PRAGMA synchronous=NORMAL;")
    except sqlite3.OperationalError:
        pass
    return conn

def init_database():
    """Initializes all SQLite database tables, indexes, and triggers."""
    conn = get_db_connection()
    cursor = conn.cursor()

    schema_sql = """
    -- 1. Courses Table
    CREATE TABLE IF NOT EXISTS courses (
        id TEXT PRIMARY KEY,
        code TEXT NOT NULL UNIQUE,
        title TEXT NOT NULL,
        description TEXT,
        credit_units INTEGER DEFAULT 2,
        icon TEXT DEFAULT 'book-open',
        color TEXT DEFAULT '#8B5A2B',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    -- 2. Topics Table
    CREATE TABLE IF NOT EXISTS topics (
        id TEXT PRIMARY KEY,
        course_id TEXT NOT NULL,
        title TEXT NOT NULL,
        sequence_order INTEGER DEFAULT 1,
        estimated_study_minutes INTEGER DEFAULT 45,
        status TEXT CHECK(status IN ('not_started', 'currently_studying', 'studied', 'needs_revision', 'mastered')) DEFAULT 'not_started',
        mastery_score REAL DEFAULT 0.0,
        last_studied_at DATETIME,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
    );

    -- 3. Subtopics Table
    CREATE TABLE IF NOT EXISTS subtopics (
        id TEXT PRIMARY KEY,
        topic_id TEXT NOT NULL,
        title TEXT NOT NULL,
        sequence_order INTEGER DEFAULT 1,
        FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE
    );

    -- 4. Documents Table (Source academic files)
    CREATE TABLE IF NOT EXISTS documents (
        id TEXT PRIMARY KEY,
        google_drive_id TEXT,
        file_name TEXT NOT NULL,
        file_extension TEXT NOT NULL,
        mime_type TEXT NOT NULL,
        file_size INTEGER DEFAULT 0,
        relative_path TEXT NOT NULL,
        file_hash TEXT NOT NULL,
        course_id TEXT,
        topic_id TEXT,
        is_duplicate BOOLEAN DEFAULT 0,
        duplicate_of_id TEXT,
        extraction_status TEXT CHECK(extraction_status IN ('pending', 'extracted', 'failed', 'ignored')) DEFAULT 'pending',
        ocr_needed BOOLEAN DEFAULT 0,
        page_or_slide_count INTEGER DEFAULT 0,
        extracted_text_length INTEGER DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE SET NULL,
        FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE SET NULL
    );

    -- 5. Document Sections Table (Extracted structured content)
    CREATE TABLE IF NOT EXISTS document_sections (
        id TEXT PRIMARY KEY,
        document_id TEXT NOT NULL,
        topic_id TEXT,
        section_title TEXT,
        page_number INTEGER,
        slide_number INTEGER,
        content TEXT NOT NULL,
        content_type TEXT CHECK(content_type IN ('text', 'heading', 'table', 'list', 'definition', 'equation', 'caption')) DEFAULT 'text',
        token_count INTEGER DEFAULT 0,
        heading_level INTEGER DEFAULT 0,
        image_references_json TEXT, -- JSON array of image file paths
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE,
        FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE SET NULL
    );

    -- 6. Generated Lessons Table (Notebook-formatted lessons)
    CREATE TABLE IF NOT EXISTS generated_lessons (
        id TEXT PRIMARY KEY,
        topic_id TEXT NOT NULL UNIQUE,
        course_id TEXT NOT NULL,
        title TEXT NOT NULL,
        introduction TEXT NOT NULL,
        learning_objectives_json TEXT NOT NULL, -- JSON array
        foundation_concepts TEXT NOT NULL,
        detailed_notes_markdown TEXT NOT NULL,
        comparisons_tables_json TEXT,          -- JSON array of structured tables
        exam_focus_points_json TEXT NOT NULL,  -- JSON array of key exam takeaways
        quick_revision_summary TEXT NOT NULL,
        source_references_json TEXT NOT NULL,  -- JSON array of original documents/pages cited
        ai_model_used TEXT DEFAULT 'gemini-2.5-flash',
        is_cached BOOLEAN DEFAULT 1,
        generated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE,
        FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
    );

    -- 7. Diagrams Table (Visual representations & extracted figures)
    CREATE TABLE IF NOT EXISTS diagrams (
        id TEXT PRIMARY KEY,
        topic_id TEXT NOT NULL,
        course_id TEXT NOT NULL,
        title TEXT NOT NULL,
        caption TEXT,
        file_path TEXT NOT NULL,
        diagram_type TEXT CHECK(diagram_type IN ('extracted_figure', 'schematic_diagram', 'svg_flowchart', 'anatomy_chart')) DEFAULT 'extracted_figure',
        labels_json TEXT, -- JSON array of clickable/hover labels
        source_reference TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE,
        FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
    );

    -- 8. Questions Table (Interactive Quiz Question Bank)
    CREATE TABLE IF NOT EXISTS questions (
        id TEXT PRIMARY KEY,
        topic_id TEXT NOT NULL,
        course_id TEXT NOT NULL,
        question_text TEXT NOT NULL,
        question_type TEXT CHECK(question_type IN ('mcq', 'written', 'fill_in_the_gap', 'true_false', 'scenario', 'diagram_based')) NOT NULL,
        difficulty TEXT CHECK(difficulty IN ('easy', 'intermediate', 'difficult', 'exam_standard')) DEFAULT 'intermediate',
        options_json TEXT,          -- JSON array: ["A", "B", "C", "D"]
        correct_answer TEXT NOT NULL,
        explanation TEXT NOT NULL,
        marking_rubric_json TEXT,   -- JSON array of key phrases / grading criteria for written answers
        source_reference TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE,
        FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
    );

    -- 9. Quiz Attempts & Answers
    CREATE TABLE IF NOT EXISTS quiz_attempts (
        id TEXT PRIMARY KEY,
        topic_id TEXT NOT NULL,
        course_id TEXT NOT NULL,
        score REAL NOT NULL,
        total_questions INTEGER NOT NULL,
        percentage REAL NOT NULL,
        duration_seconds INTEGER DEFAULT 0,
        completed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE,
        FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS quiz_answers (
        id TEXT PRIMARY KEY,
        attempt_id TEXT NOT NULL,
        question_id TEXT NOT NULL,
        user_answer TEXT,
        is_correct BOOLEAN NOT NULL,
        marks_awarded REAL DEFAULT 0.0,
        evaluation_feedback TEXT,
        FOREIGN KEY (attempt_id) REFERENCES quiz_attempts(id) ON DELETE CASCADE,
        FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
    );

    -- 10. Exam Attempts & Answers (Mock Examination Simulator)
    CREATE TABLE IF NOT EXISTS exam_attempts (
        id TEXT PRIMARY KEY,
        course_id TEXT NOT NULL,
        title TEXT NOT NULL,
        duration_minutes INTEGER NOT NULL,
        total_questions INTEGER NOT NULL,
        score REAL NOT NULL,
        percentage REAL NOT NULL,
        passed BOOLEAN NOT NULL,
        weak_topics_json TEXT,
        completed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS exam_answers (
        id TEXT PRIMARY KEY,
        exam_attempt_id TEXT NOT NULL,
        question_id TEXT NOT NULL,
        user_answer TEXT,
        is_correct BOOLEAN,
        marks_awarded REAL DEFAULT 0.0,
        evaluation_feedback TEXT,
        FOREIGN KEY (exam_attempt_id) REFERENCES exam_attempts(id) ON DELETE CASCADE,
        FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
    );

    -- 11. My Mistakes Table (Mistake Notebook)
    CREATE TABLE IF NOT EXISTS my_mistakes (
        id TEXT PRIMARY KEY,
        question_id TEXT NOT NULL UNIQUE,
        topic_id TEXT NOT NULL,
        course_id TEXT NOT NULL,
        user_last_answer TEXT,
        correct_answer TEXT NOT NULL,
        explanation TEXT NOT NULL,
        mistake_count INTEGER DEFAULT 1,
        is_resolved BOOLEAN DEFAULT 0,
        last_attempted_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE,
        FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE,
        FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
    );

    -- 12. Personal Notes, Highlights & Bookmarks
    CREATE TABLE IF NOT EXISTS personal_notes (
        id TEXT PRIMARY KEY,
        topic_id TEXT NOT NULL,
        user_note TEXT,
        highlight_color TEXT,
        highlighted_text TEXT,
        bookmark BOOLEAN DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE
    );

    -- 13. Three-Week Study Planner Table
    CREATE TABLE IF NOT EXISTS study_planner (
        id TEXT PRIMARY KEY,
        course_id TEXT NOT NULL,
        topic_id TEXT NOT NULL,
        scheduled_date DATE NOT NULL,
        session_type TEXT CHECK(session_type IN ('new_topic', 'revision', 'quiz', 'mock_exam', 'mistakes_review')) DEFAULT 'new_topic',
        status TEXT CHECK(status IN ('pending', 'completed', 'skipped', 'rescheduled')) DEFAULT 'pending',
        duration_minutes INTEGER DEFAULT 45,
        completed_at DATETIME,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
        FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE
    );

    -- 14. Study Sessions Table (Time tracking)
    CREATE TABLE IF NOT EXISTS study_sessions (
        id TEXT PRIMARY KEY,
        course_id TEXT NOT NULL,
        topic_id TEXT,
        start_time DATETIME NOT NULL,
        end_time DATETIME,
        duration_minutes INTEGER DEFAULT 0,
        notes TEXT,
        FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
        FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE SET NULL
    );

    -- 15. AI Generation Cache (Deduplication & Quota Safety)
    CREATE TABLE IF NOT EXISTS ai_generation_cache (
        prompt_hash TEXT PRIMARY KEY,
        prompt_type TEXT NOT NULL,
        model_name TEXT NOT NULL,
        response_text TEXT NOT NULL,
        tokens_used INTEGER DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    -- 16. Authenticated Google Users & Progress Sync
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        email TEXT NOT NULL UNIQUE,
        name TEXT,
        picture TEXT,
        auth_provider TEXT DEFAULT 'google',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        last_login_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS user_progress (
        user_id TEXT PRIMARY KEY,
        progress_json TEXT NOT NULL,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    );

    -- Indexes for high-speed queries
    CREATE INDEX IF NOT EXISTS idx_topics_course ON topics(course_id);
    CREATE INDEX IF NOT EXISTS idx_topics_status ON topics(status);
    CREATE INDEX IF NOT EXISTS idx_documents_course ON documents(course_id);
    CREATE INDEX IF NOT EXISTS idx_documents_hash ON documents(file_hash);
    CREATE INDEX IF NOT EXISTS idx_sections_doc ON document_sections(document_id);
    CREATE INDEX IF NOT EXISTS idx_sections_topic ON document_sections(topic_id);
    CREATE INDEX IF NOT EXISTS idx_questions_topic ON questions(topic_id);
    CREATE INDEX IF NOT EXISTS idx_questions_course ON questions(course_id);
    CREATE INDEX IF NOT EXISTS idx_questions_type ON questions(question_type);
    CREATE INDEX IF NOT EXISTS idx_mistakes_course ON my_mistakes(course_id);
    CREATE INDEX IF NOT EXISTS idx_mistakes_resolved ON my_mistakes(is_resolved);
    CREATE INDEX IF NOT EXISTS idx_planner_date ON study_planner(scheduled_date);
    """

    cursor.executescript(schema_sql)
    conn.commit()
    conn.close()
    print("Database initialized successfully at:", settings.DATABASE_PATH)

if __name__ == "__main__":
    init_database()
