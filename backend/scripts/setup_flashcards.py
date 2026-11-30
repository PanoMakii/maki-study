import sys
import hashlib
from pathlib import Path

BASE_DIR = Path(r"C:\Users\Abdulmalik\Desktop\maki-study\backend")
sys.path.insert(0, str(BASE_DIR))

from app.database import get_db_connection

def init_flashcards():
    conn = get_db_connection()
    cursor = conn.cursor()

    print("Creating flashcards and flashcard_reviews tables...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS flashcards (
            id TEXT PRIMARY KEY,
            course_id TEXT NOT NULL,
            topic_id TEXT NOT NULL,
            front_term TEXT NOT NULL,
            back_definition TEXT NOT NULL,
            mnemonic_hint TEXT,
            source_reference TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
            FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS flashcard_reviews (
            id TEXT PRIMARY KEY,
            flashcard_id TEXT NOT NULL UNIQUE,
            box INTEGER DEFAULT 1,
            ease_factor REAL DEFAULT 2.5,
            interval_days INTEGER DEFAULT 1,
            repetitions INTEGER DEFAULT 0,
            last_reviewed_at DATETIME,
            next_review_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (flashcard_id) REFERENCES flashcards(id) ON DELETE CASCADE
        );
    """)
    conn.commit()

    # Check if cards already exist
    cursor.execute("SELECT count(*) FROM flashcards")
    existing_count = cursor.fetchone()[0]
    if existing_count > 50:
        print(f"Flashcards already initialized: {existing_count} cards present.")
        conn.close()
        return

    print("Populating initial high-yield flashcard deck from questions and curriculum...")

    # 1. Populate from questions (convert high-yield MCQs into active recall flashcards)
    cursor.execute("""
        SELECT q.id, q.course_id, q.topic_id, q.question_text, q.correct_answer, q.explanation, q.source_reference
        FROM questions q
        WHERE q.question_type = 'mcq'
        ORDER BY q.created_at ASC
        LIMIT 100
    """)
    qs = cursor.fetchall()

    added = 0
    for q in qs:
        card_id = f"fc_{hashlib.md5(f'{q[0]}_fc'.encode()).hexdigest()[:12]}"
        front = q["question_text"]
        back = f"✅ {q['correct_answer']}\n\n{q['explanation']}"
        source = q["source_reference"] or "Past Question Bank"

        cursor.execute("""
            INSERT OR REPLACE INTO flashcards (id, course_id, topic_id, front_term, back_definition, mnemonic_hint, source_reference)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (card_id, q["course_id"], q["topic_id"], front, back, "Active Recall Exam Deck", source))

        cursor.execute("""
            INSERT OR IGNORE INTO flashcard_reviews (id, flashcard_id, box, interval_days, repetitions)
            VALUES (?, ?, 1, 1, 0)
        """, (f"rev_{card_id}", card_id))
        added += 1

    # 2. Add curated clinical radiography core flashcards
    core_radiography_cards = [
        {
            "course_id": "course_rdg201",
            "front": "Inverse Square Law in Radiation Physics",
            "back": "Intensity is inversely proportional to the square of the distance from the radiation source: I₁/I₂ = (D₂/D₁)². Doubling distance reduces exposure to 25% (one quarter).",
            "mnemonic": "Double the distance, quarter the dose (1/2² = 1/4).",
            "source": "Clark's Physics in Imaging"
        },
        {
            "course_id": "course_rdg201",
            "front": "ALARA Principle in Radiography",
            "back": "As Low As Reasonably Achievable: fundamental radiation safety doctrine minimizing dose through Time, Distance, and Shielding.",
            "mnemonic": "TDS: Time (minimize), Distance (maximize), Shielding (lead aprons 0.25-0.5mm Pb eq).",
            "source": "Patient Care in Imaging Technology"
        },
        {
            "course_id": "course_rdg201",
            "front": "Anode Heel Effect",
            "back": "X-ray beam intensity is greater on the cathode side than on the anode side due to target self-absorption. Thicker anatomical parts should be positioned toward the cathode.",
            "mnemonic": "Fat Cat (Cathode for thicker anatomy).",
            "source": "Clark's Physics in Imaging"
        },
        {
            "course_id": "course_ana201",
            "front": "Anatomical Position Criteria",
            "back": "Body erect, feet slightly apart, eyes facing forward, arms at sides with palms supinated (facing forward), thumbs pointing outward.",
            "mnemonic": "Palms Forward, Thumbs Out.",
            "source": "ANATOMY 201 Slide 5"
        },
        {
            "course_id": "course_pio201",
            "front": "Normal Adult Blood Cell Reference Values",
            "back": "RBC: 4.5–5.5 × 10¹²/L (male), 4.0–5.0 × 10¹²/L (female).\nWBC: 4.0–11.0 × 10⁹/L.\nPlatelets: 150–400 × 10⁹/L.\nHb: 13–18 g/dL (male), 12–16 g/dL (female).",
            "mnemonic": "Rule of 4: WBC 4-11, RBC ~4-5, Hb ~12-16.",
            "source": "PIO 201 Blood Physiology"
        },
        {
            "course_id": "course_pio203",
            "front": "Excitation-Contraction Coupling Key Trigger",
            "back": "Action potential travels down T-tubules -> Dihydropyridine (DHPR) voltage sensor activates -> Ryanodine receptor (RyR1) opens -> Ca²⁺ released from Sarcoplasmic Reticulum into sarcoplasm.",
            "mnemonic": "T-tubule -> DHPR -> RyR1 -> Ca²⁺ flood.",
            "source": "PIO 203 Excitation-Contraction Coupling"
        },
        {
            "course_id": "course_ana203",
            "front": "Three Primary Germ Layers and Derivatives",
            "back": "Ectoderm: CNS, PNS, epidermis, retina.\nMesoderm: Muscles, bones, blood, kidneys, gonads, dermis.\nEndoderm: GI tract epithelial lining, respiratory tract, liver, pancreas.",
            "mnemonic": "Ecto = Outside & Nerve; Meso = Muscle & Meat; Endo = Enteric lining.",
            "source": "Langman's Medical Embryology"
        }
    ]

    for card in core_radiography_cards:
        cursor.execute("SELECT id FROM topics WHERE course_id = ? LIMIT 1", (card["course_id"],))
        t_row = cursor.fetchone()
        t_id = t_row[0] if t_row else "top_general"

        card_id = f"fc_{hashlib.md5(card['front'].encode()).hexdigest()[:12]}"
        cursor.execute("""
            INSERT OR REPLACE INTO flashcards (id, course_id, topic_id, front_term, back_definition, mnemonic_hint, source_reference)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (card_id, card["course_id"], t_id, card["front"], card["back"], card["mnemonic"], card["source"]))

        cursor.execute("""
            INSERT OR IGNORE INTO flashcard_reviews (id, flashcard_id, box, interval_days, repetitions)
            VALUES (?, ?, 1, 1, 0)
        """, (f"rev_{card_id}", card_id))
        added += 1

    conn.commit()

    cursor.execute("SELECT count(*) FROM flashcards")
    total = cursor.fetchone()[0]
    conn.close()
    print(f"Flashcards setup complete: {total} total cards created in Leitner spaced repetition deck!")

if __name__ == "__main__":
    init_flashcards()
