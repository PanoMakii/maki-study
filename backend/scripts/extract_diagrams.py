import os
import sys
import io
import uuid
import hashlib
from pathlib import Path
from PIL import Image
import pymupdf

BASE_DIR = Path(r"C:\Users\Abdulmalik\Desktop\maki-study\backend")
sys.path.insert(0, str(BASE_DIR))

from app.database import get_db_connection
from app.config import settings

VAULT_DIR = settings.ACADEMIC_VAULT_PATH
IMAGES_DIR = settings.EXTRACTED_IMAGES_PATH
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

# Key targets for high-yield diagrams
TARGETS = [
    {
        "file_pattern": "*ANATOMY 201*.pptx",
        "course_id": "course_ana201",
        "diagram_type": "anatomy_chart",
        "topic_keyword": "Anatomy",
        "titles": [
            "Anatomical Position & Directional Axes",
            "Sagittal & Median Planes of the Human Body",
            "Coronal (Frontal) Anatomical Plane",
            "Transverse (Axial / Horizontal) Plane",
            "Anatomical Spatial Relationships"
        ]
    },
    {
        "file_pattern": "*Excitation_Contraction_Coupling*.pdf",
        "course_id": "course_pio203",
        "diagram_type": "schematic_diagram",
        "topic_keyword": "Excitable",
        "titles": [
            "Sarcomere Architecture & Z-Disc Ultrastructure",
            "T-Tubule Triad & Sarcoplasmic Reticulum Junction",
            "Excitation-Contraction Coupling Calcium Dynamics",
            "Cross-Bridge Power Stroke & ATP Hydrolysis Cycle",
            "Actin-Myosin Binding Site Regulation"
        ]
    },
    {
        "file_pattern": "*synaptic*.pptx",
        "course_id": "course_pio203",
        "diagram_type": "schematic_diagram",
        "topic_keyword": "Excitable",
        "titles": [
            "Chemical Synapse Ultrastructure & Neurotransmitter Release",
            "Neuromuscular Junction Post-Synaptic Potentials",
            "Synaptic Vesicle Exocytosis & SNARE Complex",
            "Inhibitory vs Excitatory Post-Synaptic Potentials (IPSP/EPSP)",
            "Summation Mechanisms at the Axon Hillock"
        ]
    },
    {
        "file_pattern": "*Langman*.pdf",
        "course_id": "course_ana203",
        "diagram_type": "anatomy_chart",
        "topic_keyword": "Langman",
        "titles": [
            "Trilaminar Germ Disc Formation (Ectoderm, Mesoderm, Endoderm)",
            "Gastrulation & Primitive Streak Invagination",
            "Neurulation & Neural Crest Migration",
            "Somite Differentiation into Sclerotome & Dermomyotome",
            "Embryonic Folding in the Median & Horizontal Planes"
        ]
    },
    {
        "file_pattern": "*Patient Care*.pdf",
        "course_id": "course_rdg201",
        "diagram_type": "schematic_diagram",
        "topic_keyword": "Patient Care",
        "titles": [
            "Patient Wheelchair-to-Table Transfer Mechanics",
            "Standard Isolation Precautions & Aseptic Field Setup",
            "Emergency Crash Cart Radiography Protocol",
            "Radiation Protection Shielding for Patients and Staff"
        ]
    }
]

def extract_from_pptx(filepath: Path, target_meta, conn):
    import pptx
    prs = pptx.Presentation(filepath)
    cursor = conn.cursor()
    course_id = target_meta["course_id"]

    # Find topic
    cursor.execute("SELECT id FROM topics WHERE course_id = ? LIMIT 1", (course_id,))
    t_row = cursor.fetchone()
    topic_id = t_row[0] if t_row else "top_general"

    extracted = 0
    titles = target_meta["titles"]

    for s_idx, slide in enumerate(prs.slides):
        for shape in slide.shapes:
            if shape.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.PICTURE:
                try:
                    blob = shape.image.blob
                    im = Image.open(io.BytesIO(blob))
                    if im.size[0] < 120 or im.size[1] < 120:
                        continue

                    # Convert to RGB and save as PNG
                    diag_id = f"diag_{hashlib.md5(f'{filepath.name}_{s_idx}_{extracted}'.encode()).hexdigest()[:12]}"
                    filename = f"{diag_id}.png"
                    out_path = IMAGES_DIR / filename
                    im.convert("RGB").save(out_path, format="PNG")

                    title = titles[extracted] if extracted < len(titles) else f"{filepath.stem} - Figure {extracted+1}"
                    caption = f"Extracted from {filepath.name} (Slide {s_idx+1}). Key visual for Medical Radiography."

                    cursor.execute("""
                        INSERT OR REPLACE INTO diagrams (
                            id, topic_id, course_id, title, caption, file_path, diagram_type, source_reference
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        diag_id, topic_id, course_id, title, caption,
                        f"/static/extracted_images/{filename}",
                        target_meta["diagram_type"],
                        f"{filepath.name} (Slide {s_idx+1})"
                    ))
                    extracted += 1
                except Exception as e:
                    print(f"Error extracting image on slide {s_idx+1}: {e}")

    conn.commit()
    print(f"   ✓ Extracted {extracted} diagrams from PPTX: {filepath.name}")
    return extracted

def extract_from_pdf(filepath: Path, target_meta, conn):
    doc = pymupdf.open(filepath)
    cursor = conn.cursor()
    course_id = target_meta["course_id"]

    # Find topic
    cursor.execute("SELECT id FROM topics WHERE course_id = ? LIMIT 1", (course_id,))
    t_row = cursor.fetchone()
    topic_id = t_row[0] if t_row else "top_general"

    extracted = 0
    titles = target_meta["titles"]

    for p_idx in range(min(45, len(doc))): # Inspect first 45 pages for key overview diagrams
        page = doc[p_idx]
        imgs = page.get_images()
        for img in imgs:
            if extracted >= len(titles):
                break
            xref = img[0]
            try:
                base_image = doc.extract_image(xref)
                blob = base_image["image"]
                im = Image.open(io.BytesIO(blob))
                if im.size[0] < 300 or im.size[1] < 200:
                    continue

                diag_id = f"diag_{hashlib.md5(f'{filepath.name}_{p_idx}_{extracted}'.encode()).hexdigest()[:12]}"
                filename = f"{diag_id}.png"
                out_path = IMAGES_DIR / filename
                im.convert("RGB").save(out_path, format="PNG")

                title = titles[extracted]
                caption = f"High-yield medical illustration from {filepath.name} (Page {p_idx+1}). Essential visual for radiography exam mastery."

                cursor.execute("""
                    INSERT OR REPLACE INTO diagrams (
                        id, topic_id, course_id, title, caption, file_path, diagram_type, source_reference
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    diag_id, topic_id, course_id, title, caption,
                    f"/static/extracted_images/{filename}",
                    target_meta["diagram_type"],
                    f"{filepath.name} (Page {p_idx+1})"
                ))
                extracted += 1
            except Exception as e:
                pass

        if extracted >= len(titles):
            break

    conn.commit()
    print(f"   ✓ Extracted {extracted} diagrams from PDF: {filepath.name}")
    return extracted

def main():
    print("=== EXTRACTING HIGH-YIELD ACADEMIC DIAGRAMS ===")
    conn = get_db_connection()
    total_diag = 0

    for tgt in TARGETS:
        pattern = tgt["file_pattern"]
        matched_files = list(VAULT_DIR.glob(f"**/{pattern}"))
        if not matched_files:
            continue

        filepath = matched_files[0]
        print(f"\nProcessing {filepath.name}...")
        if filepath.suffix.lower() == ".pptx":
            total_diag += extract_from_pptx(filepath, tgt, conn)
        elif filepath.suffix.lower() == ".pdf":
            total_diag += extract_from_pdf(filepath, tgt, conn)

    cursor = conn.cursor()
    cursor.execute("SELECT count(*) FROM diagrams")
    count_now = cursor.fetchone()[0]
    conn.close()

    print(f"\n=== EXTRACTION COMPLETE: {count_now} High-Yield Diagrams Now in Visual Atlas! ===")

if __name__ == "__main__":
    main()
