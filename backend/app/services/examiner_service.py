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
    def start_oral_exam(self, course_code: str, topic_title: str, context: str) -> Dict[str, Any]:
        """Initiates an interactive oral examination session with the AI professor."""
        client = ai_service._get_client()
        if not client:
            return {
                "turn": 1,
                "examiner_message": f"Welcome, candidate. We will begin your viva on {topic_title} in {course_code}. To begin: Can you define the primary anatomical or physical principles governing this topic, and state its clinical significance in radiography?",
                "is_concluded": False,
                "dialogue_history": [
                    {"role": "examiner", "text": f"Welcome, candidate. We will begin your viva on {topic_title} in {course_code}. To begin: Can you define the primary anatomical or physical principles governing this topic, and state its clinical significance in radiography?"}
                ]
            }

        prompt = f"""You are a distinguished, fair, but academically rigorous university professor conducting a viva voce (oral examination) for a Medical Radiography student.
Course: {course_code}
Topic: {topic_title}
Material:
{context[:12000]}

Your task:
Open the oral examination with a warm, professional greeting and ask the candidate your FIRST challenging, foundational oral question.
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
            data["dialogue_history"] = [{"role": "examiner", "text": data["examiner_message"]}]
            return data
        except Exception as e:
            print(f"[ExaminerService] Start failed: {e}")
            return {
                "turn": 1,
                "examiner_message": f"Good day, candidate. Let us commence your oral examination on {topic_title}. Could you please outline the key structural and functional principles relevant to this topic?",
                "is_concluded": False,
                "dialogue_history": [
                    {"role": "examiner", "text": f"Good day, candidate. Let us commence your oral examination on {topic_title}. Could you please outline the key structural and functional principles relevant to this topic?"}
                ]
            }

    def process_oral_turn(self, course_code: str, topic_title: str, dialogue_history: List[Dict[str, str]], student_answer: str, context: str) -> Dict[str, Any]:
        """Evaluates student's oral answer, gives constructive hints if incomplete, and asks a follow-up."""
        client = ai_service._get_client()
        turn_number = (len(dialogue_history) // 2) + 1
        is_final_turn = turn_number >= 4

        if not client:
            return {
                "turn": turn_number,
                "examiner_feedback": "Thank you for that response. You have addressed the primary concepts satisfactorily.",
                "examiner_message": "Session concluded. Excellent attempt at answering the foundational concepts." if is_final_turn else "Let us proceed further: How does this mechanism specifically affect radiographic contrast or patient safety in a clinical scenario?",
                "is_concluded": is_final_turn,
                "dialogue_history": dialogue_history + [
                    {"role": "student", "text": student_answer},
                    {"role": "examiner", "text": "Session concluded." if is_final_turn else "Follow-up question on clinical application."}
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
1. Evaluate what the student said. Did they miss key points? Did they make a factual error?
2. If turn < 4:
   - Provide brief, encouraging, professional feedback.
   - If they made an omission, gently challenge them: "You mentioned X, but what about Y?" without revealing the full answer.
   - Ask your next follow-up oral question.
3. If turn >= 4 (Final Turn):
   - Conclude the oral exam.
   - Provide a final performance appraisal: marks out of 10, strengths, and specific areas requiring revision.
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
            new_history = dialogue_history + [
                {"role": "student", "text": student_answer},
                {"role": "examiner", "text": data["examiner_message"]}
            ]
            data["dialogue_history"] = new_history
            return data
        except Exception as e:
            print(f"[ExaminerService] Turn processing failed: {e}")
            return {
                "turn": turn_number,
                "examiner_feedback": "Noted. Your answer contains valid elements.",
                "examiner_message": "Final assessment: Good overall recall of principles. Review terminology before exams." if is_final_turn else "Can you describe the precise anatomical positioning involved?",
                "is_concluded": is_final_turn,
                "dialogue_history": dialogue_history + [
                    {"role": "student", "text": student_answer},
                    {"role": "examiner", "text": "Can you describe the precise anatomical positioning involved?"}
                ]
            }

examiner_service = ExaminerService()
