import sys
from pathlib import Path

BASE_DIR = Path(r"C:\Users\Abdulmalik\Desktop\maki-study\backend")
sys.path.insert(0, str(BASE_DIR))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_pdf_export():
    print("Testing PDF export endpoint...")
    # First get a topic ID
    courses = client.get("/api/courses").json()
    first_course_id = courses[0]["id"]
    detail = client.get(f"/api/courses/{first_course_id}").json()
    topic_id = detail["topics"][0]["id"]

    res = client.get(f"/api/lessons/topic/{topic_id}/pdf")
    print(f"Status: {res.status_code}")
    print(f"Content-Type: {res.headers.get('content-type')}")
    print(f"PDF bytes length: {len(res.content)} bytes")
    assert res.status_code == 200
    assert len(res.content) > 1000
    assert res.content[:4] == b"%PDF"
    print("✓ Study PDF generated successfully!")

if __name__ == "__main__":
    test_pdf_export()
