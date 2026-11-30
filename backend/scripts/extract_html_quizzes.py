import os
import sys
import re
import json
import uuid
import hashlib
from pathlib import Path

BASE_DIR = Path(r"C:\Users\Abdulmalik\Desktop\maki-study\backend")
sys.path.insert(0, str(BASE_DIR))

from app.database import get_db_connection

VAULT_DIR = Path(r"C:\Users\Abdulmalik\Desktop\maki-study\data\academic_vault")

HTML_QUIZ_FILES = [
    {
        "file": VAULT_DIR / "BCH 201" / "BCH201_Amino_Acids_Quiz.html",
        "course_id": "course_bch201",
        "topic_name": "Amino Acids",
        "format": "bch_qs"
    },
    {
        "file": VAULT_DIR / "BCH 201" / "BCH201_Carbohydrates_Quiz.html",
        "course_id": "course_bch201",
        "topic_name": "Carbohydrates",
        "format": "bch_qs"
    },
    {
        "file": VAULT_DIR / "BCH 201" / "Cell_Biology_Quiz.html",
        "course_id": "course_bch201",
        "topic_name": "Cell Biology & Biomolecules",
        "format": "bch_qs"
    },
    {
        "file": VAULT_DIR / "ANA_203_Practice_CBT_No_Access_Code.html",
        "course_id": "course_ana203",
        "topic_name": "Medical Embryology & Gametogenesis CBT",
        "format": "ana_cbt"
    }
]

def extract_bch_format(content: str):
    # Look for const QS = [...]
    match = re.search(r"const\s+QS\s*=\s*(\[.*?\]);", content, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except Exception as e:
            print(f"JSON load failed on QS regex: {e}")

    # Fallback search for questions in JS arrays
    array_match = re.search(r"(\[\s*\{\s*\"q\"\s*:.*?\}\s*\])", content, re.DOTALL)
    if array_match:
        try:
            return json.loads(array_match.group(1))
        except Exception:
            pass

    return []

def extract_ana_format(content: str):
    mcqs = []
    theories = []
    
    # 1. Parse var Q = [[...], ...].map
    match_q = re.search(r"var\s+Q\s*=\s*(\[\s*\[.*?\]\s*\])\s*\.map", content, re.DOTALL)
    if match_q:
        try:
            raw_q = match_q.group(1)
            mcqs = json.loads(raw_q)
        except Exception as e:
            print(f"Failed to parse ANA var Q: {e}")
            
    # 2. Parse var T = [[...], ...]
    match_t = re.search(r"var\s+T\s*=\s*(\[.*?\]);", content, re.DOTALL)
    if match_t:
        try:
            raw_t = match_t.group(1)
            raw_t_clean = re.sub(r",\s*\]", "]", raw_t)
            theories = json.loads(raw_t_clean)
        except Exception as e:
            print(f"Failed to parse ANA var T: {e}")
            
    return {"mcqs": mcqs, "theories": theories}

def run_extraction():
    print("=== EXTRACTING LECTURER QUESTIONS FROM HTML CBTs ===")
    conn = get_db_connection()
    cursor = conn.cursor()
    total_added = 0

    for item in HTML_QUIZ_FILES:
        filepath = item["file"]
        course_id = item["course_id"]
        topic_name = item["topic_name"]
        fmt = item["format"]

        if not filepath.exists():
            print(f"File not found: {filepath.name}")
            continue

        print(f"\nProcessing: {filepath.name}...")
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()

        # Find or create Topic in DB
        cursor.execute("SELECT id FROM topics WHERE course_id = ? AND title LIKE ?", (course_id, f"%{topic_name}%"))
        row = cursor.fetchone()
        if row:
            topic_id = row[0]
        else:
            topic_id = f"top_{hashlib.md5(f'{course_id}_{topic_name}'.encode()).hexdigest()[:12]}"
            cursor.execute("""
                INSERT OR REPLACE INTO topics (id, course_id, title, sequence_order, status)
                VALUES (?, ?, ?, 1, 'not_started')
            """, (topic_id, course_id, topic_name))
            conn.commit()

        if fmt == "bch_qs":
            qs_list = extract_bch_format(content)
            print(f"   Found {len(qs_list)} BCH MCQ questions.")
            
            for idx, q_data in enumerate(qs_list, 1):
                q_text = q_data.get("q", "").strip()
                opts = q_data.get("o", [])
                expl = q_data.get("e", "").strip()

                if not q_text or not opts:
                    continue

                correct_ans = opts[0]
                letters = ["A. ", "B. ", "C. ", "D. "]
                formatted_opts = []
                for i, opt_text in enumerate(opts[:4]):
                    formatted_opts.append(f"{letters[i]}{opt_text}")

                formatted_correct = f"A. {correct_ans}"
                q_id = f"q_lecturer_{hashlib.md5(f'{topic_id}_{q_text}'.encode()).hexdigest()[:12]}"
                
                cursor.execute("""
                    INSERT OR REPLACE INTO questions (
                        id, topic_id, course_id, question_text, question_type,
                        difficulty, options_json, correct_answer, explanation,
                        source_reference
                    ) VALUES (?, ?, ?, ?, 'mcq', 'exam_standard', ?, ?, ?, ?)
                """, (
                    q_id, topic_id, course_id, q_text,
                    json.dumps(formatted_opts), formatted_correct, expl,
                    f"Lecturer Interactive CBT ({filepath.name})"
                ))
                total_added += 1

        elif fmt == "ana_cbt":
            ana_data = extract_ana_format(content)
            mcqs = ana_data["mcqs"]
            theories = ana_data["theories"]
            print(f"   Found {len(mcqs)} ANA MCQs and {len(theories)} Theory questions.")
            
            letters = ["A. ", "B. ", "C. ", "D. "]
            for q in mcqs:
                # Format: [question_text, [opt0, opt1, opt2, opt3], correct_index, explanation]
                if len(q) < 4:
                    continue
                q_text = q[0].strip()
                raw_opts = q[1]
                correct_idx = q[2]
                expl = q[3].strip()

                formatted_opts = [f"{letters[i]}{o}" for i, o in enumerate(raw_opts[:4])]
                formatted_correct = f"{letters[correct_idx]}{raw_opts[correct_idx]}"
                q_id = f"q_ana_{hashlib.md5(f'{topic_id}_{q_text}'.encode()).hexdigest()[:12]}"

                cursor.execute("""
                    INSERT OR REPLACE INTO questions (
                        id, topic_id, course_id, question_text, question_type,
                        difficulty, options_json, correct_answer, explanation,
                        source_reference
                    ) VALUES (?, ?, ?, ?, 'mcq', 'exam_standard', ?, ?, ?, ?)
                """, (
                    q_id, topic_id, course_id, q_text,
                    json.dumps(formatted_opts), formatted_correct, expl,
                    f"ANA 203 CBT Question Bank ({filepath.name})"
                ))
                total_added += 1

            for t in theories:
                # Format: [question_text, [key_point_1, key_point_2, ...]]
                if len(t) < 2:
                    continue
                t_text = t[0].strip()
                points = t[1]
                model_answer = "Model Answer / Marking Rubric:\n" + "\n".join([f"• {p}" for p in points])
                q_id = f"q_ana_th_{hashlib.md5(f'{topic_id}_{t_text}'.encode()).hexdigest()[:12]}"

                cursor.execute("""
                    INSERT OR REPLACE INTO questions (
                        id, topic_id, course_id, question_text, question_type,
                        difficulty, options_json, correct_answer, explanation,
                        marking_rubric_json, source_reference
                    ) VALUES (?, ?, ?, ?, 'written', 'exam_standard', NULL, ?, ?, ?, ?)
                """, (
                    q_id, topic_id, course_id, t_text,
                    points[0] if points else "See rubric",
                    model_answer,
                    json.dumps({"key_points": points}),
                    f"ANA 203 Theory Past Question ({filepath.name})"
                ))
                total_added += 1

        conn.commit()
        print(f"   ✓ Inserted/Updated questions for {topic_name}.")

    conn.close()
    print(f"\n=== EXTRACTION COMPLETE: Processed all files, now tracking {total_added} total past questions! ===")

if __name__ == "__main__":
    run_extraction()
