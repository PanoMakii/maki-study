import os
import sys
import json
import time
from pathlib import Path
from typing import Dict, Any, List

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.config import settings
from app.services.ai_service import ai_service

class ExaminerService:
    def _resolve_client(self, custom_api_key: str = ""):
        key = (custom_api_key or "").strip()
        if key:
            try:
                from google import genai
                return genai.Client(api_key=key)
            except Exception as e:
                print(f"[ExaminerService] Custom key error: {e}")
        return ai_service._get_client()

    def start_oral_exam(self, course_code: str, topic_title: str, context: str, custom_api_key: str = "") -> Dict[str, Any]:
        """Initiates an interactive oral examination session with the AI professor."""
        client = self._resolve_client(custom_api_key)
        if not client:
            snippet = context[:220].replace("\n", " ").strip()
            msg = (
                f"Welcome, candidate. We will begin your viva voce on {topic_title} ({course_code}). "
                f"Based on your syllabus notes ({snippet}...), please explain the foundational mechanisms and their primary clinical significance in Medical Radiography."
            )
            return {
                "turn": 1,
                "ai_powered": False,
                "examiner_message": msg,
                "is_concluded": False,
                "dialogue_history": [{"role": "examiner", "text": msg}]
            }

        prompt = f"""You are a distinguished, fair, but academically rigorous university professor conducting a viva voce (oral examination) for a Medical Radiography student.
Course: {course_code}
Topic: {topic_title}
Material:
{context[:12000]}

Your task:
Open the oral examination with a warm, professional greeting and ask the candidate your FIRST challenging, foundational oral question grounded directly in the material above.
Do NOT reveal the answer.
Return STRICT JSON:
{{
  "turn": 1,
  "examiner_message": "Opening greeting and First oral question statement here.",
  "is_concluded": false
}}
"""
        ai_service._check_rate_limit()
        try:
            resp = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
                config={"response_mime_type": "application/json", "temperature": 0.3}
            )
            data = json.loads(resp.text)
            data["ai_powered"] = True
            data["dialogue_history"] = [{"role": "examiner", "text": data["examiner_message"]}]
            return data
        except Exception as e:
            print(f"[ExaminerService] Start failed: {e}")
            msg = f"Good day, candidate. Let us commence your oral examination on {topic_title} ({course_code}). Could you outline the key structural and functional principles relevant to this topic?"
            return {
                "turn": 1,
                "ai_powered": False,
                "examiner_message": msg,
                "is_concluded": False,
                "dialogue_history": [{"role": "examiner", "text": msg}]
            }

    def process_oral_turn(self, course_code: str, topic_title: str, dialogue_history: List[Dict[str, str]], student_answer: str, context: str, custom_api_key: str = "") -> Dict[str, Any]:
        """Evaluates student's oral answer, gives constructive hints if incomplete, and asks a follow-up."""
        client = self._resolve_client(custom_api_key)
        turn_number = (len(dialogue_history) // 2) + 1
        is_final_turn = turn_number >= 4

        if not client:
            feedback = f"Good effort addressing {topic_title}. Make sure to cite exact anatomical terms, physical parameters, and clinical precautions."
            follow_up = (
                f"Session concluded. Based on your responses for {topic_title} ({course_code}), continue reviewing key mechanisms and clinical correlations for exam readiness."
                if is_final_turn
                else f"Let us dig deeper into {topic_title}: What clinical complications, positioning criteria, or safety precautions must a radiographer uphold here?"
            )
            combined = f"{feedback}\n\n{follow_up}"
            return {
                "turn": turn_number,
                "ai_powered": False,
                "examiner_feedback": feedback,
                "examiner_message": combined,
                "is_concluded": is_final_turn,
                "dialogue_history": dialogue_history + [
                    {"role": "student", "text": student_answer},
                    {"role": "examiner", "text": combined}
                ]
            }

        history_str = json.dumps(dialogue_history, indent=2)

        prompt = f"""You are a distinguished university professor conducting an oral viva examination in Medical Radiography and Medical Sciences.
Course: {course_code}
Topic: {topic_title}
Material context:
{context[:12000]}

Dialogue History so far:
{history_str}

Candidate just said:
\"\"\"{student_answer}\"\"\"

Current Turn: {turn_number} of 4.
Instructions:
1. Evaluate what the student said accurately against the material context. Point out any missing terms or errors concisely.
2. If turn < 4:
   - Provide brief, encouraging, professional feedback.
   - Ask your next targeted follow-up oral question grounded in the topic material.
3. If turn >= 4 (Final Turn):
   - Conclude the oral exam.
   - Provide a final performance appraisal: score out of 10, key strengths, and exact topics to revise.
   - Set "is_concluded": true.

Return STRICT JSON:
{{
  "turn": {turn_number},
  "examiner_feedback": "Critique of student's answer (missing points, accuracy).",
  "examiner_message": "Next oral question OR final performance appraisal summary if concluded.",
  "is_concluded": {str(is_final_turn).lower()}
}}
"""
        ai_service._check_rate_limit()
        try:
            resp = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
                config={"response_mime_type": "application/json", "temperature": 0.2}
            )
            data = json.loads(resp.text)
            fb = (data.get("examiner_feedback") or "").strip()
            msg = (data.get("examiner_message") or "").strip()
            combined = f"Feedback: {fb}\n\n{msg}" if fb and fb not in msg else msg
            new_history = dialogue_history + [
                {"role": "student", "text": student_answer},
                {"role": "examiner", "text": combined}
            ]
            data["examiner_message"] = combined
            data["dialogue_history"] = new_history
            data["ai_powered"] = True
            return data
        except Exception as e:
            print(f"[ExaminerService] Turn processing failed: {e}")
            msg = "Final assessment: Good overall recall of principles. Review terminology before exams." if is_final_turn else "Can you describe the clinical relevance and safety considerations involved?"
            return {
                "turn": turn_number,
                "ai_powered": False,
                "examiner_feedback": "Noted.",
                "examiner_message": msg,
                "is_concluded": is_final_turn,
                "dialogue_history": dialogue_history + [
                    {"role": "student", "text": student_answer},
                    {"role": "examiner", "text": msg}
                ]
            }

examiner_service = ExaminerService()
