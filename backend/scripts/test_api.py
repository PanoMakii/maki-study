import sys
from pathlib import Path

BASE_DIR = Path(r"C:\Users\Abdulmalik\Desktop\maki-study\backend")
sys.path.insert(0, str(BASE_DIR))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def run_tests():
    print("=== TESTING MAKI STUDY BACKEND API ENDPOINTS ===")
    
    # 1. Health
    res = client.get("/api/health")
    print(f"GET /api/health -> Status: {res.status_code} | {res.json()}")
    assert res.status_code == 200

    # 2. Dashboard
    res = client.get("/api/dashboard")
    dash = res.json()
    print(f"GET /api/dashboard -> Status: {res.status_code}")
    print(f"   Courses: {dash['total_courses']} | Topics: {dash['total_topics']} | Questions: {dash['total_questions']}")
    assert res.status_code == 200

    # 3. Courses
    res = client.get("/api/courses")
    courses = res.json()
    print(f"GET /api/courses -> Status: {res.status_code} | Returned {len(courses)} courses:")
    for c in courses:
        print(f"   - [{c['code']}] {c['title']} ({c['total_topics']} topics, {c['total_documents']} docs)")
    assert len(courses) >= 9

    # 4. First Course Topics
    course_id = courses[0]["id"]
    res = client.get(f"/api/courses/{course_id}")
    cdetail = res.json()
    print(f"GET /api/courses/{course_id} -> Status: {res.status_code} | Topics: {len(cdetail['topics'])}")
    assert len(cdetail["topics"]) > 0

    # 5. First Topic Detail
    topic_id = cdetail["topics"][0]["id"]
    res = client.get(f"/api/topics/{topic_id}")
    tdetail = res.json()
    print(f"GET /api/topics/{topic_id} -> Status: {res.status_code} | Title: {tdetail['title']} | Sections: {len(tdetail['sections'])}")
    assert res.status_code == 200

    # 6. Lesson Generation / Retrieval (Deterministic fallback or cached)
    res = client.get(f"/api/lessons/topic/{topic_id}")
    lesson = res.json()
    print(f"GET /api/lessons/topic/{topic_id} -> Status: {res.status_code} | Lesson Title: {lesson['title']}")
    print(f"   Objectives: {len(lesson.get('learning_objectives', []))} | Exam Points: {len(lesson.get('exam_focus_points', []))}")
    assert res.status_code == 200

    # 7. Planner
    res = client.get("/api/planner")
    planner = res.json()
    print(f"GET /api/planner -> Status: {res.status_code} | Scheduled Sessions: {len(planner['plan'])}")
    assert len(planner["plan"]) > 0

    print("\n✓ ALL BACKEND ENDPOINTS AND CORE SERVICES VERIFIED SUCCESSFULLY!")

if __name__ == "__main__":
    run_tests()
