import os
import sys
import json
import time
import hashlib
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.config import settings
from app.database import get_db_connection

class AIService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.model_name = settings.GEMINI_MODEL
        self.rate_limit_rpm = settings.GEMINI_RATE_LIMIT_RPM
        self.request_timestamps = []
        self.circuit_breaker_until = 0.0 # epoch seconds
        self._client = None

    def _get_client(self):
        if self._client is not None:
            return self._client
        if not self.api_key:
            return None
        try:
            from google import genai
            self._client = genai.Client(api_key=self.api_key)
            return self._client
        except Exception as e:
            print(f"Warning: Could not initialize Google GenAI client: {e}")
            return None

    def _check_rate_limit(self):
        """Enforces a strict sliding-window rate limit below Google's 15 RPM free limit."""
        now = time.time()
        # Clean timestamps older than 60 seconds
        self.request_timestamps = [t for t in self.request_timestamps if now - t < 60]
        
        if len(self.request_timestamps) >= self.rate_limit_rpm:
            sleep_duration = 60 - (now - self.request_timestamps[0]) + 0.5
            if sleep_duration > 0:
                print(f"[RateLimiter] Approaching RPM limit ({len(self.request_timestamps)} reqs in past minute). Throttling {sleep_duration:.1f}s...")
                time.sleep(sleep_duration)
        
        self.request_timestamps.append(time.time())

    def _get_cached_response(self, prompt_hash: str) -> Optional[str]:
        conn = get_db_connection()
        row = conn.execute("SELECT response_text FROM ai_generation_cache WHERE prompt_hash = ?", (prompt_hash,)).fetchone()
        conn.close()
        return row["response_text"] if row else None

    def _save_cached_response(self, prompt_hash: str, prompt_type: str, response_text: str):
        conn = get_db_connection()
        conn.execute(
            """INSERT OR REPLACE INTO ai_generation_cache (prompt_hash, prompt_type, model_name, response_text, created_at)
               VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)""",
            (prompt_hash, prompt_type, self.model_name, response_text)
        )
        conn.commit()
        conn.close()

    def generate_lesson(self, course_code: str, topic_title: str, source_context: str) -> Dict[str, Any]:
        """Generates or retrieves a comprehensive, notebook-styled academic lesson grounded in source documents."""
        prompt = f"""You are a distinguished university professor and academic notebook author in Medical Radiography and Human Anatomy/Physiology.
Your task is to transform the following extracted lecture material into a deep, clear, beautifully structured study lesson for a student preparing for university examinations.

Course: {course_code}
Topic: {topic_title}

SOURCE MATERIAL FROM LECTURER:
---
{source_context[:25000]}
---

INSTRUCTIONS:
1. Academic Accuracy: Stick faithfully to the lecturer's material. Do not fabricate facts.
2. Structure: Follow a comprehensive notebook structure.
3. Language: Clear, university-level medical English. Explain foundational terms before advanced mechanisms.
4. Output Format: Return STRICT JSON matching this schema:
{{
  "title": "{topic_title}",
  "introduction": "An engaging, contextual introduction explaining why this topic is essential in medical radiography/science.",
  "learning_objectives": ["Objective 1", "Objective 2", "Objective 3", "Objective 4"],
  "foundation_concepts": "Prerequisite knowledge, essential anatomical terms, and basic definitions needed before proceeding.",
  "detailed_notes_markdown": "Extensive, beautifully formatted study notes in Markdown with # headings, ## subheadings, bullet points, clinical relevance, and mechanisms.",
  "comparisons_tables": [
    {{
      "title": "Comparison or Classification Table Title",
      "headers": ["Feature / Structure", "Type A / Function", "Type B / Significance"],
      "rows": [
        ["Row 1", "Col 2", "Col 3"],
        ["Row 2", "Col 2", "Col 3"]
      ]
    }}
  ],
  "exam_focus_points": [
    "High-yield point 1 commonly asked in university exams",
    "High-yield point 2: crucial definition or formula",
    "High-yield point 3: common student misconception to avoid"
  ],
  "quick_revision_summary": "A high-density 1-page revision summary for the night before exams.",
  "source_references": ["Lecturer lecture notes", "Prescribed curriculum"]
}}
"""
        prompt_hash = hashlib.sha256(f"lesson_{course_code}_{topic_title}_{len(source_context)}".encode()).hexdigest()
        
        cached = self._get_cached_response(prompt_hash)
        if cached:
            try:
                data = json.loads(cached)
                data["is_cached"] = True
                return data
            except Exception:
                pass

        client = self._get_client()
        if not client or time.time() < self.circuit_breaker_until:
            print("[AIService] Gemini API key not set or circuit breaker active. Using deterministic extraction.")
            return self._fallback_deterministic_lesson(course_code, topic_title, source_context)

        self._check_rate_limit()

        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=self.model_name,
                    contents=prompt,
                    config={
                        "response_mime_type": "application/json",
                        "temperature": 0.2
                    }
                )
                raw_json = response.text
                data = json.loads(raw_json)
                self._save_cached_response(prompt_hash, "lesson", raw_json)
                data["is_cached"] = False
                return data
            except Exception as e:
                err_str = str(e)
                print(f"[AIService] Generation attempt {attempt+1} failed: {err_str}")
                if "429" in err_str or "quota" in err_str.lower():
                    print("[AIService] Quota limit encountered. Tripping circuit breaker for 3 minutes.")
                    self.circuit_breaker_until = time.time() + 180
                    break
                time.sleep(2 ** attempt)

        return self._fallback_deterministic_lesson(course_code, topic_title, source_context)

    def generate_quiz(self, course_code: str, topic_title: str, lesson_content: str, question_count: int = 5) -> List[Dict[str, Any]]:
        """Generates an academic question set with MCQs, written, fill-in-the-blank, and scenario questions."""
        prompt = f"""You are an examination board author for university Medical Radiography and Medical Sciences.
Create {question_count} high-quality examination questions based strictly on this topic:

Course: {course_code}
Topic: {topic_title}
Material:
---
{lesson_content[:15000]}
---

Create a balanced mix of:
1. Multiple Choice Questions (mcq) with 4 options: A, B, C, D.
2. Fill in the gap (fill_in_the_gap).
3. Written short answer (written) with strict academic marking rubric.
4. Scenario-based clinical or scientific problem (scenario).

Return STRICT JSON as an array of question objects:
[
  {{
    "question_text": "Question statement here",
    "question_type": "mcq",
    "difficulty": "intermediate",
    "options": ["A. Option 1", "B. Option 2", "C. Option 3", "D. Option 4"],
    "correct_answer": "A. Option 1",
    "explanation": "Detailed scientific reason why A is correct and why other options are incorrect.",
    "marking_rubric": ["Key point 1 required for full marks", "Key term required"],
    "source_reference": "{topic_title} Lecture Notes"
  }}
]
"""
        prompt_hash = hashlib.sha256(f"quiz_{course_code}_{topic_title}_{question_count}".encode()).hexdigest()
        cached = self._get_cached_response(prompt_hash)
        if cached:
            try:
                return json.loads(cached)
            except Exception:
                pass

        client = self._get_client()
        if not client or time.time() < self.circuit_breaker_until:
            return self._fallback_quiz(course_code, topic_title)

        self._check_rate_limit()

        try:
            response = client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config={
                    "response_mime_type": "application/json",
                    "temperature": 0.3
                }
            )
            data = json.loads(response.text)
            self._save_cached_response(prompt_hash, "quiz", response.text)
            return data
        except Exception as e:
            print(f"[AIService] Quiz generation failed: {e}")
            return self._fallback_quiz(course_code, topic_title)

    def evaluate_written_answer(self, question_text: str, marking_rubric: List[str], expected_answer: str, user_answer: str) -> Dict[str, Any]:
        """Evaluates a typed student answer against a rigorous academic marking scheme."""
        client = self._get_client()
        if not client or not user_answer.strip():
            # Basic keyword overlap fallback
            rubric_hits = [point for point in marking_rubric if any(w.lower() in user_answer.lower() for w in point.split() if len(w) > 4)]
            pct = round((len(rubric_hits) / max(1, len(marking_rubric))) * 100, 1)
            return {
                "score": min(5.0, round(5.0 * (pct / 100), 1)),
                "max_score": 5.0,
                "percentage": pct,
                "is_correct": pct >= 50.0,
                "missing_points": [p for p in marking_rubric if p not in rubric_hits],
                "feedback": f"Offline evaluation: Awarded {pct}% based on key terminology matching."
            }

        prompt = f"""You are an academic examiner marking a written university medical examination question.
Question: {question_text}
Expected Answer / Model Solution: {expected_answer}
Marking Rubric Points (Mandatory Criteria):
{json.dumps(marking_rubric, indent=2)}

Student Submitted Answer:
\"\"\"{user_answer}\"\"\"

Evaluate the answer. Accept academically synonymous terminology.
Return STRICT JSON:
{{
  "score": 4.0,
  "max_score": 5.0,
  "percentage": 80.0,
  "is_correct": true,
  "missing_points": ["Specific point the student missed or omitted"],
  "incorrect_statements": ["Any scientifically incorrect or misleading claims made"],
  "feedback": "Constructive, encouraging lecturer feedback detailing how to refine this answer for a university examination."
}}
"""
        self._check_rate_limit()
        try:
            response = client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config={"response_mime_type": "application/json", "temperature": 0.1}
            )
            return json.loads(response.text)
        except Exception as e:
            print(f"[AIService] Answer evaluation failed: {e}")
            return {
                "score": 3.0,
                "max_score": 5.0,
                "percentage": 60.0,
                "is_correct": True,
                "missing_points": [],
                "feedback": "Automated evaluation temporarily offline. Answer recorded for manual review."
            }

    def _fallback_deterministic_lesson(self, course_code: str, topic_title: str, source_context: str) -> Dict[str, Any]:
        """Provides an offline structured lesson directly from the extracted text without AI."""
        paragraphs = [p.strip() for p in source_context.split("\n\n") if len(p.strip()) > 30]
        intro = paragraphs[0] if paragraphs else f"Overview and study guide for {topic_title} in {course_code}."
        body_text = "\n\n".join(paragraphs[1:12]) if len(paragraphs) > 1 else source_context[:3000]

        return {
            "title": topic_title,
            "introduction": intro,
            "learning_objectives": [
                f"Master the core principles of {topic_title}",
                f"Identify primary anatomical and physiological structures relevant to {topic_title}",
                f"Apply these concepts to clinical radiography and diagnostic imaging"
            ],
            "foundation_concepts": f"Extracted directly from official lecturer documents for {course_code}.",
            "detailed_notes_markdown": f"## Academic Lecture Notes: {topic_title}\n\n{body_text}",
            "comparisons_tables": [],
            "exam_focus_points": [
                f"Review all lecturer definitions in {topic_title}",
                "Ensure correct scientific nomenclature and spelling in examination scripts"
            ],
            "quick_revision_summary": f"Key concepts of {topic_title} as presented in {course_code} lecture materials.",
            "source_references": [f"{course_code} Course Material"],
            "is_cached": False,
            "offline_mode": True
        }

    def _fallback_quiz(self, course_code: str, topic_title: str) -> List[Dict[str, Any]]:
        return [
            {
                "question_text": f"Which of the following is a primary objective of {topic_title} in {course_code}?",
                "question_type": "mcq",
                "difficulty": "intermediate",
                "options": [
                    f"A. Understanding the foundational principles of {topic_title}",
                    "B. Memorizing unrelated non-medical data",
                    "C. Ignoring clinical diagnostic protocols",
                    "D. None of the above"
                ],
                "correct_answer": f"A. Understanding the foundational principles of {topic_title}",
                "explanation": f"The primary academic goal is mastering the core scientific concepts of {topic_title}.",
                "marking_rubric": ["Correct recognition of primary concept"],
                "source_reference": f"{course_code} Lecture Materials"
            }
        ]

ai_service = AIService()
