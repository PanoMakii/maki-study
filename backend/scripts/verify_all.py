import sys
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db_connection

def test_full_system():
    print("==================================================")
    print("      MAKI STUDY END-TO-END VERIFICATION")
    print("==================================================")
    client = TestClient(app)

    # 1. Test Static Frontend Mount
    res = client.get("/")
    assert res.status_code == 200, f"Frontend mount failed: {res.status_code}"
    assert "<title>MAKI Study" in res.text or "doctype html" in res.text.lower(), "Frontend HTML not served properly"
    print(" [✓] Static Frontend & PWA Mount: HTTP 200 OK")

    # 2. Test Dashboard
    res = client.get("/api/dashboard")
    assert res.status_code == 200, "Dashboard failed"
    dash = res.json()
    print(f" [✓] Dashboard: {dash['total_courses']} Courses, {dash['total_topics']} Topics, {dash['total_questions']} Questions")

    # 3. Test Courses & Topics
    res = client.get("/api/courses")
    assert res.status_code == 200
    courses = res.json()
    assert len(courses) > 0, "No courses returned"
    sample_course = courses[0]
    print(f" [✓] Courses API: Returned {len(courses)} courses (Sample: {sample_course['code']})")

    res = client.get(f"/api/courses/{sample_course['id']}")
    assert res.status_code == 200
    cdetail = res.json()
    assert len(cdetail["topics"]) > 0, "No topics in course"
    sample_topic = cdetail["topics"][0]
    print(f" [✓] Course Detail API: {sample_course['code']} has {len(cdetail['topics'])} topics")

    # 4. Test Lesson Generation / Caching
    res = client.get(f"/api/lessons/topic/{sample_topic['id']}")
    assert res.status_code == 200
    lesson = res.json()
    assert "detailed_notes_markdown" in lesson
    print(f" [✓] Notebook Lesson API: Generated/Retrieved lesson for '{sample_topic['title']}' (Cached: {lesson.get('is_cached')})")

    # 5. Test PDF Generation
    res = client.get(f"/api/lessons/topic/{sample_topic['id']}/pdf")
    assert res.status_code == 200
    assert res.headers.get("content-type") == "application/pdf"
    assert len(res.content) > 1000
    print(f" [✓] Study Guide PDF API: Generated printable PDF ({len(res.content):,} bytes)")

    # 6. Test Quiz Centre
    res = client.get(f"/api/quizzes/topic/{sample_topic['id']}")
    assert res.status_code == 200
    quiz = res.json()
    print(f" [✓] Quiz Centre API: Retrieved {len(quiz.get('questions', []))} questions for topic")

    # 7. Test CBT Exam Hall Simulator
    # A: Course-specific exam
    res = client.post("/api/exams/generate", json={
        "course_id": "course_ana203",
        "question_count": 5,
        "duration_minutes": 15
    })
    assert res.status_code == 200
    exam = res.json()
    assert exam["total_questions"] > 0
    print(f" [✓] CBT Exam Generator (ANA 203): {exam['total_questions']} questions generated")

    # B: Comprehensive exam across all courses
    res = client.post("/api/exams/generate", json={
        "course_id": "all",
        "question_count": 10,
        "duration_minutes": 20
    })
    assert res.status_code == 200
    exam_all = res.json()
    assert exam_all["total_questions"] > 0
    print(f" [✓] CBT Exam Generator (Comprehensive All-Courses): {exam_all['total_questions']} questions generated")

    # C: Exam Submission & Evaluation
    first_q = exam["questions"][0]
    res = client.post("/api/exams/submit", json={
        "course_id": "course_ana203",
        "exam_title": "ANA 203 Verification Mock",
        "duration_minutes": 15,
        "answers": [
            {"question_id": first_q["id"], "user_answer": first_q["correct_answer"]}
        ]
    })
    assert res.status_code == 200
    sub_res = res.json()
    assert sub_res["score"] == 1.0
    print(f" [✓] CBT Exam Evaluator: Scored {sub_res['score']}/{sub_res['total_questions']} ({sub_res['percentage']}%)")

    # D: Exam History
    res = client.get("/api/exams/history")
    assert res.status_code == 200
    history = res.json()
    assert len(history) > 0
    print(f" [✓] CBT Exam History: {len(history)} recorded exam attempts")

    # 8. Test 3-Week Study Planner & Recalculate
    res = client.get("/api/planner")
    assert res.status_code == 200
    plan_data = res.json()
    print(f" [✓] Planner API: {len(plan_data.get('plan', []))} scheduled study sessions")

    res = client.post("/api/planner/recalculate", json={"exam_date": "2026-12-20"})
    assert res.status_code == 200
    recalc = res.json()
    assert recalc["success"] is True
    print(f" [✓] Planner Recalculate API: Recalculated for exam on {recalc['exam_date']} ({recalc['days_available']} days remaining)")

    # 9. Test Mistakes Notebook
    res = client.get("/api/mistakes")
    assert res.status_code == 200
    mistakes = res.json()
    print(f" [✓] Mistakes Notebook: Tracking {len(mistakes)} mistake entries")

    # 10. Test Visual Atlas & Diagrams API
    res = client.get("/api/diagrams")
    assert res.status_code == 200
    diags = res.json()
    assert len(diags) > 0, "No diagrams returned"
    print(f" [✓] Visual Atlas API: {len(diags)} clinical & anatomical diagrams ready (Sample: '{diags[0]['title']}')")

    # 11. Test Global Academic Concept Search
    res = client.get("/api/search?q=sarcomere")
    assert res.status_code == 200
    search_data = res.json()
    assert search_data["total_matches"] > 0
    print(f" [✓] Global Search API: Found {search_data['total_matches']} matches for 'sarcomere' across sections & diagrams")

    # 12. Test Leitner Spaced Repetition Flashcards API
    res = client.get("/api/flashcards")
    assert res.status_code == 200
    fc_list = res.json()
    assert len(fc_list) > 0, "No flashcards returned"

    res_st = client.get("/api/flashcards/stats")
    assert res_st.status_code == 200
    stats = res_st.json()
    assert stats["total_cards"] > 0

    first_card = fc_list[0]
    res_rev = client.post(f"/api/flashcards/{first_card['id']}/review", json={"rating": "good"})
    assert res_rev.status_code == 200
    assert res_rev.json()["success"] is True
    print(f" [✓] Flashcards API: {stats['total_cards']} active flashcards in Leitner deck (Review verified: Box {res_rev.json()['box']})")

    # 13. Test Practical Spotter Bell-Ringer API
    res_spot = client.get("/api/spotters?limit=5")
    assert res_spot.status_code == 200
    spotters_data = res_spot.json()
    assert spotters_data["total_stations"] > 0
    first_st = spotters_data["stations"][0]

    res_sub_spot = client.post("/api/spotters/submit", json={
        "station_answers": [
            {"diagram_id": first_st["diagram_id"], "user_answer": first_st["correct_answer"]}
        ]
    })
    assert res_sub_spot.status_code == 200
    spot_eval = res_sub_spot.json()
    assert spot_eval["score"] == 1
    print(f" [✓] Spotter Bell-Ringer API: {spotters_data['total_stations']} stations generated (Grading verified: {spot_eval['score']}/{spot_eval['total_stations']} - {spot_eval['grade_classification']})")

    # 14. Test CGPA Forecaster & Anki Deck Export
    res_cgpa = client.get("/api/analytics/cgpa")
    assert res_cgpa.status_code == 200
    cgpa_data = res_cgpa.json()
    assert "cgpa" in cgpa_data
    assert len(cgpa_data["courses"]) > 0

    res_anki = client.get("/api/analytics/export-anki")
    assert res_anki.status_code == 200
    assert "MAKI_Study" in res_anki.text
    print(f" [✓] CGPA Forecaster & Anki Export API: Projected CGPA {cgpa_data['cgpa']}/5.00 ({cgpa_data['degree_class']}); Anki deck: {len(res_anki.content):,} bytes")

    # 15. Test Google Drive Documents & RDG 203 Catalog
    res_docs = client.get("/api/documents")
    assert res_docs.status_code == 200
    docs_list = res_docs.json()
    assert len(docs_list) >= 35, f"Expected >=35 Drive docs, got {len(docs_list)}"
    rdg203_docs = [d for d in docs_list if d.get("course_id") == "course_rdg203"]
    assert len(rdg203_docs) >= 5, f"Expected >=5 RDG 203 PDFs, got {len(rdg203_docs)}"
    print(f" [✓] Google Drive Reader API: {len(docs_list)} Drive documents linked ({len(rdg203_docs)} in RDG 203)")

    # 16. Test TTS Document Text Endpoint & Cram Sheets
    res_tts = client.get(f"/api/documents/{rdg203_docs[0]['id']}/text")
    assert res_tts.status_code == 200
    assert res_tts.json()["total_chunks"] >= 1

    res_cram = client.get("/api/lessons/cram-sheets")
    assert res_cram.status_code == 200
    assert len(res_cram.json()) >= 10
    print(f" [✓] PDFs Text-to-Speech & Cram Sheets API: {len(res_cram.json())} cram sheets ready")

    # 17. Test Failed & Flagged Exam Questions -> My Mistakes & Resolve + Google Auth Sync
    flagged_q = exam_all["questions"][0]
    res_flag_sub = client.post("/api/exams/submit", json={
        "course_id": "course_all",
        "exam_title": "Flagged & Mistake Verification",
        "duration_minutes": 10,
        "answers": [{"question_id": flagged_q["id"], "user_answer": flagged_q["correct_answer"]}],
        "flagged_ids": [flagged_q["id"]]
    })
    assert res_flag_sub.status_code == 200
    mistakes_after = client.get("/api/mistakes").json()
    matched_m = [m for m in mistakes_after if m["question_id"] == flagged_q["id"]]
    assert len(matched_m) == 1 and matched_m[0]["is_resolved"] == 0
    res_resolve = client.post(f"/api/mistakes/{matched_m[0]['id']}/resolve")
    assert res_resolve.status_code == 200 and res_resolve.json()["is_resolved"] is True

    res_auth = client.post("/api/auth/google", json={"email": "verify_test@gmail.com", "name": "MAKI Verify"})
    assert res_auth.status_code == 200 and "token" in res_auth.json()
    print(f" [✓] Flagged->Mistakes Resolution & Google Sync API: Verified cleanly")

    print("\n==================================================")
    print("     ALL 17 SUBSYSTEM VERIFICATIONS PASSED!      ")
    print("==================================================")

if __name__ == "__main__":
    test_full_system()
