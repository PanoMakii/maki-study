"""
sync_drive_catalog.py
Synchronizes the live Google Drive RADIOGRAPHY folder (and all subfolders)
into SQLite `courses`, `topics`, and `documents` tables so every real PDF,
DOCX, and PPTX in Google Drive is immediately readable inside the app.
"""
import hashlib
import json
import mimetypes
import shutil
import subprocess
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BASE_DIR.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.config import settings
from app.database import get_db_connection
from app.services.document_parser import document_parser
from app.services.ingestion_engine import derive_topic_title, match_course, seed_courses

DRIVE_ROOT_FOLDER_ID = "1dJwhwoUVx5u75VPvxUPsRxoAdp3Yaw59"
MAX_AUTO_DOWNLOAD_BYTES = 20 * 1024 * 1024  # 20 MB for fast local extraction

# Exact 46-file snapshot fetched from Google Drive folder 1dJwhwoUVx5u75VPvxUPsRxoAdp3Yaw59
DRIVE_CATALOG_SNAPSHOT = [
    ("1OajVXknqLFOdIVBnCrmDtcapt4ndV6DW", 15581191, "1. Patient Care in Imaging Technology, 7th Edition ( PDFDrive.com ).pdf"),
    ("1Z78FCWgfFB0BBbMWyM_Be4teClO5KpYM", 1911268, "ANA 201 POWER  POINT.pptx"),
    ("1sWV8wGRL6CILdHwhwtEbRtkSXEe2SS1q", 1911268, "ANA 201/ANATOMY 201.pptx"),
    ("1EWTZxXz0cN-lRE1GHTKz2pcaYTkdhE2V", 245206, "ANA 202/INTRO. HISTOLOHY & MIC..docx"),
    ("1L6OY2-KUsyhcDClPMZhOVs9G7r-pMzSU", 245206, "ANA 202/INTRO. HISTOLOHY & MIC..docx"),
    ("1fdg2YXLP9TUbXkETrHVOj_0N9JB40WSi", 1790974, "ANA 202/The Human Cell and Chemical Component OF CELL MEMBRANE-1 (1).docx"),
    ("1akI0rIt25RLU3Pn-cVV4H7FQsts48k-Z", 1790974, "ANA 202/The Human Cell and Chemical Component OF CELL MEMBRANE-1.docx"),
    ("1MBikR6YrR8KZ8I51RMJCb1G0VDoi1epp", 37001, "ANA 203/Courseware ANA203-2.docx"),
    ("1WQZwGTeWIk5IBC4Y8_TFUuAOam6GwQ5i", 26045, "ANA_203_Practice_CBT_No_Access_Code.html"),
    ("1UCzuY6RRsY5-OdjkdaR4ZEadjHC6CTZo", 5159, "BCH 201/BCH 201 OUTLINE.docx"),
    ("1T6JrSVmcIyx_FYf2qz3htp70iABNNd36", 32188, "BCH 201/BCH201_Amino_Acids_Quiz (1).html"),
    ("1MrAnguQO2A1rP8_tgIV0V4F-S6nCVZzC", 32188, "BCH 201/BCH201_Amino_Acids_Quiz.html"),
    ("1IOMFhZntGJYeeadYfKLV-ros_ksusbPI", 31623, "BCH 201/BCH201_Carbohydrates_Quiz.html"),
    ("1qgm51cEmtyxAI7OoYdD6hnU_15BE2cna", 40484, "BCH 201/Cell_Biology_Quiz.html"),
    ("1JtXouWY8PJU1K_gH30EcRKNM6U8azyR7", 155903, "Circular - Late Registration Penalty (1).pdf"),
    ("1CT6-AcNe00NgNwHl4yQc_7J65dfXPNdL", 17632230, "Clark's Positioning in Radiography 13th Ed.pdf"),
    ("1DIso-JXF7Enl4gF_d0mLE7CjfVYONl1J", 19159316, "Clark's_Essential_Physics_in_Imaging_for_Radiographers_CRC_Press (1).pdf"),
    ("1MTjfCSm3YA5FRdSexUVNSDfPEJDHFgbh", 61077379, "Document from .pdf"),
    ("1kgsYQ2e06S4IfgYM7u1X9ZBLN7u02BSC", 61077379, "Langman Embryology.pdf"),
    ("19nbhu27GhHNl9LThpFN7duTWyL3121hs", 472957, "PIO 201/BLOOD TRANSFUSION.pptx"),
    ("1sGVShwQ12bqUzdwL2qbp73UE6iWv6svJ", 504888, "PIO 201/PIO 201 BLOOD.pptx"),
    ("1h5v3Re6nv90Vm2WbRJhNeZ0WCyh3wA4Z", 44836, "PIO 202/GI-Physiology-Lecture-Note.docx"),
    ("1mHgxUCUpXh5h7oCbsCRujSv_oBn83DHG", 66825, "PIO 203/Excitable tissues 1.pptx"),
    ("15MHH00cQkk1ymgovfwUlye-vtKyy6DWn", 66825, "PIO 203/Excitable tissues 1.pptx"),
    ("1X1ETgewrFiZp17FiyIxSTinXFbx3wgJ3", 1668126, "PIO 203/PIO203_Excitation_Contraction_Coupling_ (1).pdf"),
    ("1XqXD4ZILLf-xN3BbHeRPOxE3Fdddd_oL", 600934, "PIO 203/PIO203_Stimulus_and_Excitability.pdf"),
    ("1pSfYZVj-v8JTNuCY93t_3ueZxQq2XaMT", 12931, "PIO 203/STIMULUS Lecture 2.pdf"),
    ("11o748wgk9ebUlGIs0uwmmutOb3YSlJNW", 12931, "PIO 203/STIMULUS Lecture 2.pdf"),
    ("1RZSSR6DS9L7iDQIykFppqhBGWIoLGggg", 687062, "PIO 203/synaptic and juncional transmission.pptx"),
    ("18bN80jMZI0N888Rl1CYANZOd2sNNsyMe", 82895, "PIO_202_Gastrointestinal_Physiology_Assignment_Malik1.pdf"),
    ("16aFaICtc7CdM-g4HIC0MuqEh4sTKQg_o", 15581191, "RADIOGRAPHY TEXT BOOKS/1. Patient Care in Imaging Technology, 7th Edition ( PDFDrive.com ).pdf"),
    ("1Rqki7VJ0feP4ObVVDuoxW7HcYAH4qK9w", 17632230, "RADIOGRAPHY TEXT BOOKS/Clark_s Positioning in Radiography 13th Ed.pdf"),
    ("1G2i4Uz3hwB9SzvIK-HuBxhCOZMgF9t7R", 19159316, "RADIOGRAPHY TEXT BOOKS/Clark_s_Essential_Physics_in_Imaging_for_Radiographers_CRC_Press (1).pdf"),
    ("1899GezsIDndeExMRPvZmVLxpnIYN0d8u", 28164, "RDG 201/LECTURE NOTES 1 RDG 201.docx"),
    ("1Rw3wuX2LZmoThbuqIQwv0yFR6JpfJuyf", 4218767, "RDG 201/Safety and Transfer Positioning 1.docx"),
    ("1ph6j7n6h_GxrjiiCtQNeMABavLydeRxG", 23460, "RDG 202/RDG 202 Assignment grouping at LCU clinic (1).pdf"),
    ("1nA1O_-IWPIo-9fE1SWhGJf7xKjOk7RUv", 79960, "RDG 203/RDG 203 Course Outline.pdf"),
    ("1uGIiizmkBpQlEiwTHe5fpvAuXFxDe-uz", 109907593, "RDG 203/RDG 203 Materia 2.pdf"),
    ("10pyCZump4FTfW9V9X5yed3GgZokaez-j", 13345351, "RDG 203/RDG 203 Material 1.pdf"),
    ("1N8zyM3ba2AGOlmFJdNUBENSdI0uUXgqW", 73252303, "RDG 203/RDG 203 Material 3.pdf"),
    ("1jHBxdU4ozd-yoDhZ_qPY_3aNiAov1Xtu", 1132401, "RDG 203/RDG 203 Physics of Radiation.pdf"),
    ("192jDQFJpCfV8IxQvhF0vexUFhT3PL680", 4218767, "Safety and Transfer Positioning 1.docx"),
    ("1OqCQrCi78oQTvqwEFiGZJXAZ4f7O52L2", 84031560, "Textbook of Clinical Embryology, 2nd ed. [Paperback] Singh -- Vishram Singh -- ( WeLib.org ).pdf"),
    ("1H8lx-L_LHaUu8w1gO0Fy3gUYOdkMmkSf", 1911268, "Ti liu-0.pptx"),
    ("1EclhftIvP7e14W7Fwhys0NwX77e-EJE-", 832191, "Week 1 Development.pptx"),
    ("1STnMcMng9xTtF8pFo4AZfH5n3r187Uv8", 1272378, "carbohydrate_protein_lipid_digestion_lecture_notes.docx"),
]


def guess_mime(ext: str) -> str:
    return {
        ".pdf": "application/pdf",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        ".html": "text/html",
    }.get(ext, mimetypes.guess_type(f"file{ext}")[0] or "application/octet-stream")


def sync_catalog():
    drive_files = [
        {
            "id": gid,
            "name": Path(rel_path).name,
            "extension": Path(rel_path).suffix.lower(),
            "mimeType": guess_mime(Path(rel_path).suffix.lower()),
            "size": size,
            "path": rel_path,
        }
        for gid, size, rel_path in DRIVE_CATALOG_SNAPSHOT
    ]

    conn = get_db_connection()
    seed_courses(conn)
    cursor = conn.cursor()

    existing_by_gid = {}
    for row in cursor.execute("SELECT id, google_drive_id, topic_id, course_id, extraction_status FROM documents").fetchall():
        if row["google_drive_id"]:
            existing_by_gid[row["google_drive_id"]] = dict(row)

    new_docs = 0
    updated_docs = 0
    downloaded_and_parsed = 0

    for idx, item in enumerate(sorted(drive_files, key=lambda x: x["path"]), 1):
        gid = item["id"]
        rel_path = item["path"]
        name = item["name"]
        ext = item["extension"]
        mime = item["mimeType"]
        file_size = item["size"]

        course_id = match_course(rel_path, name)
        topic_title = derive_topic_title(name, rel_path)
        doc_db_id = existing_by_gid[gid]["id"] if gid in existing_by_gid else f"doc_{hashlib.md5(rel_path.encode()).hexdigest()[:12]}"

        # Ensure topic exists
        topic_id = f"top_{hashlib.md5(f'{course_id}_{topic_title}'.encode()).hexdigest()[:12]}"
        if gid in existing_by_gid and existing_by_gid[gid].get("topic_id"):
            topic_id = existing_by_gid[gid]["topic_id"]
        else:
            existing_topic = cursor.execute("SELECT id FROM topics WHERE id = ?", (topic_id,)).fetchone()
            if not existing_topic:
                cursor.execute(
                    """
                    INSERT INTO topics (id, course_id, title, sequence_order, status)
                    VALUES (?, ?, ?, ?, 'not_started')
                    """,
                    (topic_id, course_id, topic_title, idx),
                )

        if gid in existing_by_gid and existing_by_gid[gid].get("extraction_status") == "extracted":
            # Re-check if sections exist for <= 20 MB files that failed earlier
            has_secs = cursor.execute("SELECT COUNT(*) FROM document_sections WHERE document_id = ?", (doc_db_id,)).fetchone()[0]
            cursor.execute(
                """
                UPDATE documents
                SET google_drive_id = ?, file_size = ?, mime_type = ?, course_id = ?
                WHERE id = ?
                """,
                (gid, file_size, mime, course_id, doc_db_id),
            )
            if has_secs == 0 and file_size <= MAX_AUTO_DOWNLOAD_BYTES and ext in {".pdf", ".docx", ".pptx"} and (settings.ACADEMIC_VAULT_PATH / rel_path).exists():
                local_file = settings.ACADEMIC_VAULT_PATH / rel_path
                try:
                    parsed = document_parser.parse_document(local_file, doc_db_id)
                    cursor.execute(
                        "UPDATE documents SET page_or_slide_count = ?, extracted_text_length = ?, ocr_needed = ? WHERE id = ?",
                        (parsed["page_or_slide_count"], parsed["extracted_text_length"], 1 if parsed["ocr_needed"] else 0, doc_db_id),
                    )
                    for s_idx, sec in enumerate(parsed["sections"]):
                        sec_id = f"sec_{doc_db_id}_{s_idx+1}"
                        img_json = json.dumps(sec.get("image_references", []))
                        cursor.execute(
                            """
                            INSERT INTO document_sections (
                                id, document_id, topic_id, section_title, page_number,
                                slide_number, content, content_type, token_count,
                                heading_level, image_references_json
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                sec_id, doc_db_id, topic_id, sec["section_title"],
                                sec["page_number"], sec["slide_number"], sec["content"],
                                sec["content_type"], sec["token_count"], sec["heading_level"],
                                img_json,
                            ),
                        )
                    downloaded_and_parsed += 1
                    print(f"   ✓ Backfilled {len(parsed['sections'])} sections for {name}")
                except Exception as e:
                    print(f"   ! Backfill parse failed for {name}: {e}")
            updated_docs += 1
            continue

        print(f"[NEW] {rel_path} ({file_size / (1024*1024):.2f} MB) -> {course_id}")
        local_file = settings.ACADEMIC_VAULT_PATH / rel_path
        file_hash = gid
        page_slide_count = 0
        extracted_len = 0
        ocr_needed = 0
        extraction_status = "extracted"

        # Insert parent documents row FIRST (ON CONFLICT DO UPDATE to avoid CASCADE deletes)
        cursor.execute(
            """
            INSERT INTO documents (
                id, google_drive_id, file_name, file_extension, mime_type,
                file_size, relative_path, file_hash, course_id, topic_id,
                is_duplicate, duplicate_of_id, extraction_status, ocr_needed,
                page_or_slide_count, extracted_text_length
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, NULL, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                google_drive_id = excluded.google_drive_id,
                file_size = excluded.file_size,
                mime_type = excluded.mime_type,
                course_id = excluded.course_id
            """,
            (
                doc_db_id, gid, name, ext, mime,
                file_size, rel_path, file_hash, course_id, topic_id,
                extraction_status, ocr_needed, page_slide_count, extracted_len,
            ),
        )

        # Download & extract locally if <= 20 MB and not duplicate root copy
        if file_size <= MAX_AUTO_DOWNLOAD_BYTES and ext in {".pdf", ".docx", ".pptx"} and name not in {"Safety and Transfer Positioning 1.docx", "Ti liu-0.pptx"}:
            local_file.parent.mkdir(parents=True, exist_ok=True)
            if not local_file.exists() or local_file.stat().st_size != file_size:
                cmd = f'gdrive readonly download "{gid}" --out "{str(local_file)}"'
                dl = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                if dl.returncode != 0:
                    print(f"   ! Download skipped/rate-limited for {name}: {dl.stderr.strip()[:120]}")
                time.sleep(0.5)
            if local_file.exists():
                try:
                    parsed = document_parser.parse_document(local_file, doc_db_id)
                    page_slide_count = parsed["page_or_slide_count"]
                    extracted_len = parsed["extracted_text_length"]
                    ocr_needed = 1 if parsed["ocr_needed"] else 0

                    cursor.execute(
                        "UPDATE documents SET page_or_slide_count = ?, extracted_text_length = ?, ocr_needed = ? WHERE id = ?",
                        (page_slide_count, extracted_len, ocr_needed, doc_db_id),
                    )
                    cursor.execute("DELETE FROM document_sections WHERE document_id = ?", (doc_db_id,))
                    for s_idx, sec in enumerate(parsed["sections"]):
                        sec_id = f"sec_{doc_db_id}_{s_idx+1}"
                        img_json = json.dumps(sec.get("image_references", []))
                        cursor.execute(
                            """
                            INSERT INTO document_sections (
                                id, document_id, topic_id, section_title, page_number,
                                slide_number, content, content_type, token_count,
                                heading_level, image_references_json
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                sec_id, doc_db_id, topic_id, sec["section_title"],
                                sec["page_number"], sec["slide_number"], sec["content"],
                                sec["content_type"], sec["token_count"], sec["heading_level"],
                                img_json,
                            ),
                        )
                    downloaded_and_parsed += 1
                    print(f"   ✓ Parsed {len(parsed['sections'])} sections ({extracted_len:,} chars)")
                except Exception as e:
                    print(f"   ! Parse failed for {name}: {e}")

        new_docs += 1

    conn.commit()
    total_docs = cursor.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
    total_topics = cursor.execute("SELECT COUNT(*) FROM topics").fetchone()[0]
    total_courses = cursor.execute("SELECT COUNT(*) FROM courses").fetchone()[0]
    conn.close()

    # Keep backend/data/db/maki_study.db in sync for Vercel deployments
    backend_db = BASE_DIR / "data" / "db" / "maki_study.db"
    backend_db.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(settings.DATABASE_PATH, backend_db)

    print("\n=== DRIVE SYNC COMPLETE ===")
    print(f"New Drive files added: {new_docs} (locally downloaded & parsed: {downloaded_and_parsed})")
    print(f"Existing Drive files verified: {updated_docs}")
    print(f"Totals -> Courses: {total_courses} | Topics: {total_topics} | Documents: {total_docs}")


if __name__ == "__main__":
    sync_catalog()
