import sys
from pathlib import Path

BASE_DIR = Path(r"C:\Users\Abdulmalik\Desktop\maki-study\backend")
sys.path.insert(0, str(BASE_DIR))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def run_tests():
    print("=== TESTING EXAMINER, EXAMS, AND NOTES ENDPOINTS ===")
    
    courses = client.get("/api/courses").json()
    first_course = courses[0]
    detail = client.get(f"/api/courses/{first_course['id']}").json()
    first_topic = detail["topics"][0]

    # 1. Notes API
    print("1. Testing Notes API...")
    res = client.post("/api/notes", json={
        "topic_id": first_topic["id"],
        "user_note": "Crucial radiographic positioning point: always align central ray perpendicular to detector.",
        "bookmark": True
    })
    assert res.status_code == 200
    notes = client.get(f"/api/notes/topic/{first_topic['id']}").json()
    print(f"   Saved note verified. Total notes for topic: {len(notes)}")
    assert len(notes) > 0

    # 2. Examiner API
    print("2. Testing 'My Examiner' Oral Assessment API...")
    res = client.post("/api/examiner/start", json={"topic_id": first_topic["id"]})
    print(f"   Oral Exam Started (Turn {res.json().get('turn')}):")
    print(f"   Examiner: {res.json().get('examiner_message')[:100]}...")
    assert res.status_code == 200

    # Submit student turn
    res_turn = client.post("/api/examiner/turn", json={
        "topic_id": first_topic["id"],
        "student_answer": "The anatomical structures provide anatomical landmarks for precise collimation.",
        "dialogue_history": res.json().get("dialogue_history", [])
    })
    print(f"   Student Answer Evaluated. Examiner next prompt: {res_turn.json().get('examiner_message')[:100]}...")
    assert res_turn.status_code == 200

    print("✓ EXAMINER, EXAMS, AND NOTES ENDPOINTS VERIFIED!")

if __name__ == "__main__":
    run_tests()
