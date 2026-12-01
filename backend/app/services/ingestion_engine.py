import os
import sys
import re
import json
import uuid
import hashlib
from pathlib import Path
from typing import Dict, Any, List

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.config import settings
from app.database import get_db_connection
from app.services.document_parser import document_parser

COURSES_SEED = [
    {
        "id": "course_ana201",
        "code": "ANA 201",
        "title": "General & Gross Human Anatomy",
        "description": "Anatomical terminology, skeletal system, muscular system, anatomical planes, and gross body organization.",
        "icon": "bone",
        "color": "#8B4513"
    },
    {
        "id": "course_ana202",
        "code": "ANA 202",
        "title": "Histology & Cytology",
        "description": "Microscopy techniques, cellular biology, cell membrane components, transport mechanisms, and fundamental tissue types.",
        "icon": "microscope",
        "color": "#2E8B57"
    },
    {
        "id": "course_ana203",
        "code": "ANA 203",
        "title": "Systemic Anatomy & Medical Embryology",
        "description": "Human embryonic development, germ layers, organogenesis, and systemic anatomical structures.",
        "icon": "baby",
        "color": "#9370DB"
    },
    {
        "id": "course_bch201",
        "code": "BCH 201",
        "title": "General Medical Biochemistry",
        "description": "Chemistry and metabolism of carbohydrates, amino acids, proteins, and lipids; digestion and biochemical cellular kinetics.",
        "icon": "flask-conical",
        "color": "#4682B4"
    },
    {
        "id": "course_pio201",
        "code": "PIO 201",
        "title": "Blood & Cardiovascular Physiology",
        "description": "Physiology of blood, plasma proteins, erythrocytes, erythropoiesis, blood groups, and transfusion science.",
        "icon": "droplet",
        "color": "#DC143C"
    },
    {
        "id": "course_pio202",
        "code": "PIO 202",
        "title": "Gastrointestinal Physiology",
        "description": "Functional organization of the GI tract, gastric secretions, pancreatic enzymes, hepatobiliary system, motility, and absorption.",
        "icon": "utensils",
        "color": "#D2691E"
    },
    {
        "id": "course_pio203",
        "code": "PIO 203",
        "title": "Neurophysiology & Excitable Tissues",
        "description": "Resting membrane potential, action potential dynamics, stimulus thresholds, excitation-contraction coupling, and synaptic transmission.",
        "icon": "zap",
        "color": "#FF8C00"
    },
    {
        "id": "course_rdg201",
        "code": "RDG 201",
        "title": "Radiographic Foundations & Patient Care",
        "description": "Introduction to medical radiography, radiological protection, patient transfer, immobilisation, infection control, and clinical safety.",
        "icon": "radiation",
        "color": "#1E90FF"
    },
    {
        "id": "course_rdg202",
        "code": "RDG 202",
        "title": "Clinical Radiographic Practice",
        "description": "Clinical hospital postings, diagnostic imaging departmental workflows, and radiological positioning practice.",
        "icon": "hospital",
        "color": "#20B2AA"
    },
    {
        "id": "course_rdg203",
        "code": "RDG 203",
        "title": "Radiation Physics & Radiographic Materials",
        "description": "Physics of ionizing radiation, X-ray production, photon interactions, radiographic equipment, and clinical modules.",
        "icon": "atom",
        "color": "#0F766E"
    },
    {
        "id": "course_ref",
        "code": "REFERENCE",
        "title": "Core Prescribed Textbooks & Atlas",
        "description": "Comprehensive reference volumes including Clark's Positioning in Radiography, Clark's Physics, and Langman's Embryology.",
        "icon": "library",
        "color": "#4B0082"
    }
]

def seed_courses(conn):
    cursor = conn.cursor()
    for c in COURSES_SEED:
        cursor.execute("""
            INSERT INTO courses (id, code, title, description, icon, color)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                code = excluded.code,
                title = excluded.title,
                description = excluded.description,
                icon = excluded.icon,
                color = excluded.color
        """, (c["id"], c["code"], c["title"], c["description"], c["icon"], c["color"]))
    conn.commit()
    print(f"Seeded {len(COURSES_SEED)} academic courses into database.")

def match_course(rel_path: str, filename: str) -> str:
    path_lower = rel_path.lower()
    name_lower = filename.lower()
    
    if "ana 201" in path_lower or "anatomy 201" in name_lower:
        return "course_ana201"
    elif "ana 202" in path_lower or "histolohy" in name_lower or "human cell" in name_lower:
        return "course_ana202"
    elif "ana 203" in path_lower or "ana_203" in name_lower or "ana203" in name_lower or "embryology" in name_lower or "week 1 development" in name_lower:
        return "course_ana203"
    elif "bch 201" in path_lower or "bch201" in name_lower or "carbohydrate" in name_lower or "cell_biology" in name_lower:
        return "course_bch201"
    elif "pio 201" in path_lower or "blood" in name_lower:
        return "course_pio201"
    elif "pio 202" in path_lower or "gi-physiology" in name_lower or "gastrointestinal" in name_lower:
        return "course_pio202"
    elif "pio 203" in path_lower or "excitable" in name_lower or "stimulus" in name_lower or "synaptic" in name_lower:
        return "course_pio203"
    elif "rdg 201" in path_lower or "patient care" in name_lower or "safety and transfer" in name_lower:
        return "course_rdg201"
    elif "rdg 202" in path_lower or "lcu clinic" in name_lower:
        return "course_rdg202"
    elif "rdg 203" in path_lower or "rdg 203" in name_lower or "physics of radiation" in name_lower:
        return "course_rdg203"
    elif "text books" in path_lower or "clark" in name_lower:
        return "course_ref"
    return "course_ref"

def derive_topic_title(filename: str, rel_path: str) -> str:
    clean = Path(filename).stem
    # Remove redundant numbering and artifacts
    clean = re.sub(r"^\d+\.\s*", "", clean)
    clean = re.sub(r"\(\d+\)$", "", clean)
    clean = re.sub(r"\( PDFDrive\.com \)", "", clean, flags=re.I)
    clean = re.sub(r"_CRC_Press.*", "", clean, flags=re.I)
    clean = clean.replace("_", " ").strip()
    return clean

def run_ingestion():
    print("=== STARTING ACADEMIC DOCUMENT INGESTION ===")
    conn = get_db_connection()
    seed_courses(conn)
    
    vault_dir = settings.ACADEMIC_VAULT_PATH
    manifest_path = settings.DATA_DIR / "vault_manifest.json"
    
    manifest_items = []
    if manifest_path.exists():
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest_items = json.load(f).get("items", [])

    print(f"Manifest contains {len(manifest_items)} items.")

    seen_hashes: Dict[str, str] = {}
    total_sections_count = 0
    total_topics_count = 0

    for idx, item in enumerate(manifest_items, 1):
        rel_path = item["path"]
        name = item["name"]
        file_hash = item.get("sha256", "")
        file_id = item["id"]
        file_size = item["size"]
        ext = item["extension"]
        mime = item["mimeType"]

        local_file = vault_dir / rel_path
        if not local_file.exists():
            print(f"[{idx}/{len(manifest_items)}] File missing locally: {rel_path}")
            continue

        course_id = match_course(rel_path, name)
        topic_title = derive_topic_title(name, rel_path)
        
        # Check duplicate
        is_dup = file_hash in seen_hashes and file_size > 0
        dup_of = seen_hashes.get(file_hash) if is_dup else None

        doc_db_id = f"doc_{hashlib.md5(rel_path.encode()).hexdigest()[:12]}"
        
        if not is_dup:
            seen_hashes[file_hash] = doc_db_id

        # Create or find Topic
        topic_id = f"top_{hashlib.md5(f'{course_id}_{topic_title}'.encode()).hexdigest()[:12]}"
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM topics WHERE id = ?", (topic_id,))
        if not cursor.fetchone():
            cursor.execute("""
                INSERT INTO topics (id, course_id, title, sequence_order, status)
                VALUES (?, ?, ?, ?, 'not_started')
            """, (topic_id, course_id, topic_title, idx))
            total_topics_count += 1

        if is_dup:
            print(f"[{idx}/{len(manifest_items)}] [DUPLICATE] {name} (Duplicate of {dup_of})")
            cursor.execute("""
                INSERT OR REPLACE INTO documents (
                    id, google_drive_id, file_name, file_extension, mime_type,
                    file_size, relative_path, file_hash, course_id, topic_id,
                    is_duplicate, duplicate_of_id, extraction_status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, 'ignored')
            """, (doc_db_id, file_id, name, ext, mime, file_size, rel_path, file_hash, course_id, topic_id, dup_of))
            conn.commit()
            continue

        print(f"[{idx}/{len(manifest_items)}] [PARSING] {name} ({file_size/(1024*1024):.2f} MB)...")
        try:
            parsed = document_parser.parse_document(local_file, doc_db_id)
            page_slide_count = parsed["page_or_slide_count"]
            extracted_len = parsed["extracted_text_length"]
            ocr_needed = parsed["ocr_needed"]
            sections = parsed["sections"]

            cursor.execute("""
                INSERT OR REPLACE INTO documents (
                    id, google_drive_id, file_name, file_extension, mime_type,
                    file_size, relative_path, file_hash, course_id, topic_id,
                    is_duplicate, duplicate_of_id, extraction_status, ocr_needed,
                    page_or_slide_count, extracted_text_length
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, NULL, 'extracted', ?, ?, ?)
            """, (doc_db_id, file_id, name, ext, mime, file_size, rel_path, file_hash, course_id, topic_id, ocr_needed, page_slide_count, extracted_len))

            # Delete old sections if re-ingesting
            cursor.execute("DELETE FROM document_sections WHERE document_id = ?", (doc_db_id,))
            
            for s_idx, sec in enumerate(sections):
                sec_id = f"sec_{doc_db_id}_{s_idx+1}"
                img_json = json.dumps(sec.get("image_references", []))
                cursor.execute("""
                    INSERT INTO document_sections (
                        id, document_id, topic_id, section_title, page_number,
                        slide_number, content, content_type, token_count,
                        heading_level, image_references_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    sec_id, doc_db_id, topic_id, sec["section_title"],
                    sec["page_number"], sec["slide_number"], sec["content"],
                    sec["content_type"], sec["token_count"], sec["heading_level"],
                    img_json
                ))
                total_sections_count += 1

            conn.commit()
            print(f"   ✓ Extracted {len(sections)} sections ({extracted_len:,} chars).")
        except Exception as e:
            print(f"   ✗ Parsing failed for {name}: {e}")
            cursor.execute("""
                INSERT OR REPLACE INTO documents (
                    id, google_drive_id, file_name, file_extension, mime_type,
                    file_size, relative_path, file_hash, course_id, topic_id,
                    is_duplicate, extraction_status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 'failed')
            """, (doc_db_id, file_id, name, ext, mime, file_size, rel_path, file_hash, course_id, topic_id))
            conn.commit()

    conn.close()
    print("\n=== INGESTION COMPLETE ===")
    print(f"Total Topics Created: {total_topics_count}")
    print(f"Total Structured Sections Indexed: {total_sections_count}")

if __name__ == "__main__":
    run_ingestion()
