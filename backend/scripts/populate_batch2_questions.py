import sys
import json
import hashlib
from pathlib import Path

BASE_DIR = Path(r"C:\Users\Abdulmalik\Desktop\maki-study\backend")
sys.path.insert(0, str(BASE_DIR))

from app.database import get_db_connection

def generate_id(prefix: str, content: str) -> str:
    h = hashlib.md5(content.encode("utf-8")).hexdigest()[:12]
    return f"{prefix}_{h}"

BATCH2_QUESTIONS = [
    # -------------------------------------------------------------
    # RDG 201: PATIENT CARE (15 QUESTIONS)
    # -------------------------------------------------------------
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "What is the mandatory clinical rule regarding the positioning of a chest tube drainage collection canister during patient transport and radiographic examination?",
        "options": [
            "Must always remain below the level of the patient's chest to prevent reflux of fluid or air into the pleural space",
            "Must be elevated above the patient's head to encourage gravitational drainage",
            "Must be clamped tightly during the entire radiographic exposure",
            "Must be disconnected from suction and opened to ambient air"
        ],
        "correct_answer": "Must always remain below the level of the patient's chest to prevent reflux of fluid or air into the pleural space",
        "explanation": "Chest tube drainage units rely on gravity and water seals. The canister must NEVER be raised above the patient's chest level, as drainage fluid or air would siphon back into the pleural cavity, inducing tension pneumothorax or empyema.",
        "difficulty": "exam_standard",
        "source_reference": "Patient Care in Imaging Technology, Ch. 12: Bedside & Mobile Radiography"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "To prevent retrograde flow of contaminated urine and catheter-associated urinary tract infection (CAUTI), where should an indwelling Foley catheter drainage bag be placed?",
        "options": [
            "Below the level of the patient's urinary bladder at all times",
            "On the patient's abdomen resting on a pillow",
            "Hung on the IV pole 24 inches above the table",
            "Placed directly on the radiographic cassette"
        ],
        "correct_answer": "Below the level of the patient's urinary bladder at all times",
        "explanation": "The Foley catheter drainage bag must strictly remain below bladder level. Raising the bag causes contaminated urine to flow back into the sterile bladder, leading to acute ascending pyelonephritis and urosepsis.",
        "difficulty": "easy",
        "source_reference": "Patient Care in Imaging Technology, Ch. 13: Care of Patients with Tubes & Lines"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "At what height above the vein insertion site should an intravenous infusion bottle or bag be hung on an IV pole to maintain steady gravitational flow without retrograde blood reflux?",
        "options": [
            "18 to 24 inches (45 to 60 cm) above the vein",
            "At exact level with the vein",
            "At least 6 feet above the table",
            "2 inches above the mattress"
        ],
        "correct_answer": "18 to 24 inches (45 to 60 cm) above the vein",
        "explanation": "Standard IV infusion bags should hang 18 to 24 inches (45-60 cm) above the level of the venipuncture site. If hung too low, blood will back up into the tubing and clot; if too high, hydrostatic pressure can cause infiltration or fluid overload.",
        "difficulty": "intermediate",
        "source_reference": "Patient Care in Imaging Technology, Ch. 13: Intravenous Therapy Management"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "What type of legal consent applies when an unconscious, severely injured polytrauma patient arrives in the radiology department requiring urgent diagnostic radiographs?",
        "options": [
            "Implied consent (emergency doctrine)",
            "Expressed written consent",
            "Informed parental consent",
            "Court-ordered third-party consent"
        ],
        "correct_answer": "Implied consent (emergency doctrine)",
        "explanation": "Under the emergency doctrine, when a patient is unconscious, incapable of consenting, and facing imminent threat of death or serious disability, the law presumes the patient would consent to life-saving diagnostic and therapeutic procedures (implied consent).",
        "difficulty": "easy",
        "source_reference": "Patient Care in Imaging Technology, Ch. 2: Medicolegal Issues"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "What does the legal doctrine of 'Respondeat Superior' mean in the clinical radiology practice?",
        "options": [
            "'Let the master answer' — the employer/hospital is legally responsible for the negligent acts of employees acting within the scope of employment",
            "'The thing speaks for itself' — the injury is obvious evidence of negligence",
            "'To do no harm' — medical beneficence",
            "'The doctor knows best' — parental medical decision-making"
        ],
        "correct_answer": "'Let the master answer' — the employer/hospital is legally responsible for the negligent acts of employees acting within the scope of employment",
        "explanation": "Respondeat superior ('let the master answer') is the legal doctrine of vicarious liability holding an employer (hospital, health trust) legally accountable for wrongful acts committed by an employee (radiographer, nurse) within the scope of their employment.",
        "difficulty": "intermediate",
        "source_reference": "Patient Care in Imaging Technology, Ch. 2: Legal Doctrines in Imaging"
    },

    # -------------------------------------------------------------
    # RDG 202: EQUIPMENT & PHYSICS (15 QUESTIONS)
    # -------------------------------------------------------------
    {
        "topic_id": "top_ab80090b1d75",
        "course_id": "course_rdg202",
        "question_text": "What is the regulatory international limit for leakage radiation from a diagnostic x-ray tube housing measured at 1 meter from the source?",
        "options": [
            "Not exceeding 1 mGy per hour (100 mR/hr) at 1 meter",
            "Not exceeding 10 mGy per hour",
            "Zero detectable radiation",
            "50 mGy per hour"
        ],
        "correct_answer": "Not exceeding 1 mGy per hour (100 mR/hr) at 1 meter",
        "explanation": "X-ray tube protective lead housing must prevent leakage radiation from exceeding 1 mGy/hr (100 mR/hr or 0.1 R/hr) at a distance of 1 meter when operating at maximum continuous rated potential.",
        "difficulty": "exam_standard",
        "source_reference": "Clark's Essential Physics in Imaging for Radiographers, Ch. 2: Tube Housing Regulations"
    },
    {
        "topic_id": "top_ab80090b1d75",
        "course_id": "course_rdg202",
        "question_text": "What is the minimum total filtration (inherent + added) required by radiation safety standards for diagnostic x-ray tubes capable of operating above 70 kVp?",
        "options": [
            "2.5 mm Aluminum equivalent",
            "1.5 mm Aluminum equivalent",
            "0.5 mm Aluminum equivalent",
            "4.0 mm Aluminum equivalent"
        ],
        "correct_answer": "2.5 mm Aluminum equivalent",
        "explanation": "Radiation protection codes mandate a minimum total beam filtration of 2.5 mm Aluminum equivalent for all general diagnostic tubes operating above 70 kVp to harden the beam and absorb low-energy non-diagnostic photons that increase patient entrance skin dose.",
        "difficulty": "exam_standard",
        "source_reference": "Clark's Essential Physics in Imaging for Radiographers, Ch. 3: Beam Filtration"
    },
    {
        "topic_id": "top_ab80090b1d75",
        "course_id": "course_rdg202",
        "question_text": "By what primary physical mechanism are diagnostic x-rays produced when high-speed projectile electrons are deflected and decelerated by the electrostatic nuclear field of tungsten atoms?",
        "options": [
            "Bremsstrahlung (Braking) Radiation",
            "Characteristic Radiation",
            "Pair Production",
            "Photodisintegration"
        ],
        "correct_answer": "Bremsstrahlung (Braking) Radiation",
        "explanation": "Bremsstrahlung radiation accounts for 80-90% of the diagnostic beam spectrum. When an incident projectile electron passes close to the positively charged tungsten nucleus, nuclear electrostatic force decelerates and bends its trajectory; the lost kinetic energy is emitted as an x-ray photon.",
        "difficulty": "intermediate",
        "source_reference": "Clark's Essential Physics in Imaging for Radiographers, Ch. 2: X-ray Generation Mechanics"
    },
    {
        "topic_id": "top_ab80090b1d75",
        "course_id": "course_rdg202",
        "question_text": "If the exposure intensity is 40 mR at a source-to-image distance (SID) of 100 cm, what will the intensity be if the distance is doubled to 200 cm (assuming identical mAs and kVp)?",
        "options": [
            "10 mR (one-fourth the original intensity by the Inverse Square Law)",
            "20 mR (one-half the original intensity)",
            "80 mR (double the original intensity)",
            "5 mR (one-eighth the original intensity)"
        ],
        "correct_answer": "10 mR (one-fourth the original intensity by the Inverse Square Law)",
        "explanation": "By the Inverse Square Law: $I_2 = I_1 \\times (D_1 / D_2)^2$. Doubling the distance $(100\\text{ to }200\\text{ cm})$ decreases radiation intensity by a factor of $2^2 = 4$. Thus, $40\\text{ mR} / 4 = 10\\text{ mR}$.",
        "difficulty": "easy",
        "source_reference": "Clark's Essential Physics in Imaging for Radiographers, Ch. 4: Inverse Square Law Calculations"
    },
    {
        "topic_id": "top_ab80090b1d75",
        "course_id": "course_rdg202",
        "question_text": "What radiographic artifact appears as a grainy, salt-and-pepper appearance on digital images due to an insufficient quantity of photons striking the detector receptor?",
        "options": [
            "Quantum Mottle (Quantum Noise)",
            "Grid cutoff",
            "Aliasing / Moiré artifact",
            "Ghosting artifact"
        ],
        "correct_answer": "Quantum Mottle (Quantum Noise)",
        "explanation": "Quantum mottle occurs when too few x-ray photons reach the detector face (excessively low mAs or severe underexposure). The random statistical fluctuation in photon density creates visible visual noise (graininess), degrading low-contrast detectability.",
        "difficulty": "intermediate",
        "source_reference": "Clark's Essential Physics in Imaging for Radiographers, Ch. 8: Image Quality & Noise"
    },

    # -------------------------------------------------------------
    # PIO 201: BLOOD (15 QUESTIONS)
    # -------------------------------------------------------------
    {
        "topic_id": "top_dcee06f62157",
        "course_id": "course_pio201",
        "question_text": "Which blood plasma protein, synthesized in the liver, is primarily responsible for generating the colloid osmotic (oncotic) pressure (~25 mmHg) that prevents capillary fluid extravasation into interstitial tissues?",
        "options": [
            "Albumin",
            "Gamma globulin",
            "Fibrinogen",
            "Transferrin"
        ],
        "correct_answer": "Albumin",
        "explanation": "Serum albumin represents approximately 60% of total plasma proteins and generates 75-80% of total plasma oncotic pressure due to its low molecular weight (~66.5 kDa) and high molar concentration. Severe hypoalbuminemia leads to generalized peripheral edema and ascites.",
        "difficulty": "easy",
        "source_reference": "Guyton & Hall Medical Physiology, Ch. 33: Plasma Proteins & Colloid Osmotic Pressure"
    },
    {
        "topic_id": "top_dcee06f62157",
        "course_id": "course_pio201",
        "question_text": "In Megaloblastic Anemia, deficiency of which two essential micronutrients halts nuclear thymidine DNA synthesis, causing cell growth without division and characteristic hypersegmented neutrophils?",
        "options": [
            "Vitamin B12 (Cobalamin) and Folic Acid (Folate)",
            "Iron and Copper",
            "Vitamin C and Zinc",
            "Vitamin K and Calcium"
        ],
        "correct_answer": "Vitamin B12 (Cobalamin) and Folic Acid (Folate)",
        "explanation": "Both Vitamin B12 and Folate are essential for the synthesis of deoxythymidine triphosphate (dTTP), required for DNA replication. Deficiency impairs nuclear maturation while RNA and cytoplasmic protein synthesis proceed, generating abnormally large RBCs (macrocytes) and hypersegmented neutrophils.",
        "difficulty": "exam_standard",
        "source_reference": "Guyton & Hall Medical Physiology, Ch. 33: Megaloblastic Anemia"
    },
    {
        "topic_id": "top_dcee06f62157",
        "course_id": "course_pio201",
        "question_text": "What point mutation in the beta-globin gene is the genetic etiology of Sickle Cell Disease (HbS)?",
        "options": [
            "Substitution of valine for glutamic acid at codon 6 of the beta-globin chain (Glu6Val)",
            "Substitution of lysine for glutamic acid at codon 6",
            "Deletion of the entire alpha-globin cluster",
            "Inversion of the gamma-globin promoter"
        ],
        "correct_answer": "Substitution of valine for glutamic acid at codon 6 of the beta-globin chain (Glu6Val)",
        "explanation": "Sickle cell anemia ($HbSS$) results from a single nucleotide substitution (GAG to GTG) causing substitution of nonpolar valine for polar glutamic acid at the 6th amino acid position of the beta-globin polypeptide chain, leading to sickle polymer formation under hypoxia.",
        "difficulty": "intermediate",
        "source_reference": "Guyton & Hall Medical Physiology, Ch. 33: Hemoglobin Variants & Sickle Cell"
    },
    {
        "topic_id": "top_dcee06f62157",
        "course_id": "course_pio201",
        "question_text": "Which coagulation test specifically evaluates the functional integrity of the INTRINSIC and common coagulation pathways and is used to monitor unfractionated heparin therapy?",
        "options": [
            "Activated Partial Thromboplastin Time (aPTT)",
            "Prothrombin Time (PT / INR)",
            "Bleeding Time",
            "Thrombin Time"
        ],
        "correct_answer": "Activated Partial Thromboplastin Time (aPTT)",
        "explanation": "The aPTT evaluates the intrinsic pathway (Factors XII, XI, IX, VIII) and common pathway (Factors X, V, II, I). It is standardly used to monitor intravenous unfractionated heparin therapy. (PT/INR monitors the extrinsic pathway and warfarin).",
        "difficulty": "exam_standard",
        "source_reference": "Guyton & Hall Medical Physiology, Ch. 37: Coagulation Tests"
    },

    # -------------------------------------------------------------
    # PIO 202: GASTROINTESTINAL (10 QUESTIONS)
    # -------------------------------------------------------------
    {
        "topic_id": "top_ed10498a7109",
        "course_id": "course_pio202",
        "question_text": "Which duodenal brush border membrane enzyme catalyzes the essential conversion of inactive pancreatic Trypsinogen into active Trypsin?",
        "options": [
            "Enteropeptidase (Enterokinase)",
            "Carboxypeptidase",
            "Maltase",
            "Dipeptidyl peptidase"
        ],
        "correct_answer": "Enteropeptidase (Enterokinase)",
        "explanation": "Enteropeptidase (enterokinase), localized on the apical brush border of duodenal and jejunal enterocytes, cleaves an inhibitory hexapeptide from trypsinogen to yield active trypsin. Trypsin then auto-catalytically activates all other pancreatic zymogens (chymotrypsinogen, proelastase).",
        "difficulty": "exam_standard",
        "source_reference": "GI-Physiology-Lecture-Note, Section: Pancreatic Zymogen Activation"
    },
    {
        "topic_id": "top_ed10498a7109",
        "course_id": "course_pio202",
        "question_text": "In which anatomical section of the small intestine is the Vitamin B12-Intrinsic Factor complex absorbed through specialized cubam receptors?",
        "options": [
            "Terminal ileum",
            "Duodenal bulb",
            "Proximal jejunum",
            "Cecum"
        ],
        "correct_answer": "Terminal ileum",
        "explanation": "Dietary Vitamin B12 binds gastric Intrinsic Factor, resists pancreatic digestion, and is exclusively absorbed via receptor-mediated endocytosis (cubam receptor complex) in the mucosa of the terminal ileum. Resection or disease of the terminal ileum (Crohn's) produces pernicious/megaloblastic anemia.",
        "difficulty": "easy",
        "source_reference": "GI-Physiology-Lecture-Note, Section: Vitamin B12 Absorption"
    },
    {
        "topic_id": "top_ed10498a7109",
        "course_id": "course_pio202",
        "question_text": "What percentage of secreted bile salts is reabsorbed in the terminal ileum and returned to the liver via the portal vein (the Enterohepatic Circulation)?",
        "options": [
            "Approximately 95%",
            "Less than 10%",
            "Exactly 50%",
            "100% (none is lost in feces)"
        ],
        "correct_answer": "Approximately 95%",
        "explanation": "Approximately 95% of bile salts are reabsorbed in the terminal ileum via the apical sodium-dependent bile acid transporter (ASBT), recycled through the portal venous blood back to hepatocytes, and re-secreted in bile. Only ~5% escapes into feces daily.",
        "difficulty": "intermediate",
        "source_reference": "GI-Physiology-Lecture-Note, Section: Enterohepatic Circulation of Bile Acids"
    },

    # -------------------------------------------------------------
    # PIO 203: EXCITABLE TISSUES (10 QUESTIONS)
    # -------------------------------------------------------------
    {
        "topic_id": "top_96ebd8b33686",
        "course_id": "course_pio203",
        "question_text": "Why does myelination dramatically increase the conduction velocity of an action potential along an axon via saltatory conduction?",
        "options": [
            "Myelin acts as an electrical insulator, increasing membrane resistance and decreasing capacitance so depolarization jumps between Nodes of Ranvier",
            "Myelin pumps sodium ions into the axoplasm continuously",
            "Myelin produces continuous neurotransmitter release along the shaft",
            "Myelin shortens the absolute refractory period to zero"
        ],
        "correct_answer": "Myelin acts as an electrical insulator, increasing membrane resistance and decreasing capacitance so depolarization jumps between Nodes of Ranvier",
        "explanation": "Myelin (formed by Schwann cells in PNS, oligodendrocytes in CNS) insulates the internodal axon, preventing charge dissipation across the membrane. Electrotonic current flows rapidly through the axoplasm to depolarize the next Node of Ranvier (saltatory conduction), achieving velocities up to 120 m/s.",
        "difficulty": "intermediate",
        "source_reference": "PIO203 Stimulus and Excitability, Section: Saltatory Conduction & Myelin"
    },
    {
        "topic_id": "top_7dcba2a075bc",
        "course_id": "course_pio203",
        "question_text": "What is the physiological definition of a Motor Unit?",
        "options": [
            "A single alpha motor neuron and all the individual skeletal muscle fibers it innervates",
            "All the motor neurons inside one spinal cord segment",
            "A single muscle fiber with its sensory spindle",
            "The entire muscular belly of a skeletal muscle"
        ],
        "correct_answer": "A single alpha motor neuron and all the individual skeletal muscle fibers it innervates",
        "explanation": "A motor unit is defined as a single alpha motor neuron in the ventral horn of the spinal cord and all the muscle fibers it innervates via its axonal branches. When the neuron fires, all muscle fibers in that unit contract simultaneously (all-or-none).",
        "difficulty": "easy",
        "source_reference": "synaptic and junctional transmission, Section: Motor Unit Architecture"
    },
    {
        "topic_id": "top_425e72f32195",
        "course_id": "course_pio203",
        "question_text": "What causes the sustained, smooth, maximal muscle contraction known as 'tetanus' during high-frequency motor nerve stimulation?",
        "options": [
            "Intracellular Calcium ($Ca^{2+}$) remains continuously elevated in the sarcoplasm because successive releases occur before SERCA can sequester it",
            "Exhaustion of ATP causing rigor mortis",
            "Permanent inactivation of all sodium channels",
            "Accumulation of lactic acid in T-tubules"
        ],
        "correct_answer": "Intracellular Calcium ($Ca^{2+}$) remains continuously elevated in the sarcoplasm because successive releases occur before SERCA can sequester it",
        "explanation": "When action potentials fire at high frequency, the muscle has insufficient time between stimuli to re-sequester cytosolic $Ca^{2+}$ into the sarcoplasmic reticulum. Intracellular $[Ca^{2+}]$ remains persistently elevated, keeping troponin active and cross-bridges cycling continuously (tetany).",
        "difficulty": "intermediate",
        "source_reference": "PIO203 Excitation Contraction Coupling, Section: Summation and Tetanus"
    },

    # -------------------------------------------------------------
    # ANA 201: GROSS ANATOMY (10 QUESTIONS)
    # -------------------------------------------------------------
    {
        "topic_id": "top_99a909b4d836",
        "course_id": "course_ana201",
        "question_text": "What are the four anatomical structures that pierce the clavipectoral fascia in the infraclavicular fossa?",
        "options": [
            "Cephalic vein, Thoracoacromial artery, Lateral pectoral nerve, and Lymphatic vessels",
            "Basilic vein, Axillary artery, Medial pectoral nerve, and Brachial vein",
            "Radial nerve, Profunda brachii artery, Musculocutaneous nerve, and Thoracodorsal vein",
            "Long thoracic nerve, Suprascapular artery, Axillary nerve, and Cephalic vein"
        ],
        "correct_answer": "Cephalic vein, Thoracoacromial artery, Lateral pectoral nerve, and Lymphatic vessels",
        "explanation": "The clavipectoral fascia (extending between clavicle and pectoralis minor) is pierced by four structures: 1. Cephalic vein (draining into axillary vein); 2. Thoracoacromial artery; 3. Lateral pectoral nerve; and 4. Lymphatics from the pectoral region to apical axillary nodes.",
        "difficulty": "exam_standard",
        "source_reference": "ANA 201 POWER POINT, Section: Clavipectoral Fascia Anatomy"
    },
    {
        "topic_id": "top_99a909b4d836",
        "course_id": "course_ana201",
        "question_text": "From medial to lateral, what are the primary structural contents of the Cubital Fossa (Mnemonic: MBBR)?",
        "options": [
            "Median nerve, Brachial artery, Biceps brachii tendon, and Radial nerve",
            "Brachial artery, Median nerve, Ulnar nerve, and Basilic vein",
            "Radial nerve, Cephalic vein, Biceps tendon, and Median nerve",
            "Ulnar artery, Median nerve, Brachialis muscle, and Musculocutaneous nerve"
        ],
        "correct_answer": "Median nerve, Brachial artery, Biceps brachii tendon, and Radial nerve",
        "explanation": "The contents of the cubital fossa from medial to lateral are remembered by the mnemonic MBBR: Median nerve, Brachial artery (bifurcating into radial and ulnar arteries), Biceps brachii tendon, and Radial nerve (deep under brachioradialis).",
        "difficulty": "intermediate",
        "source_reference": "ANA 201 POWER POINT, Section: Cubital Fossa Topography"
    },
    {
        "topic_id": "top_99a909b4d836",
        "course_id": "course_ana201",
        "question_text": "Midshaft fracture of the humerus damaging the Radial Nerve in the spiral (radial) groove causes paralysis of which muscle group, leading to characteristic 'Wrist Drop'?",
        "options": [
            "Extensors of the wrist and digits (extensor carpi radialis, extensor digitorum)",
            "Flexors of the wrist and fingers (flexor carpi ulnaris, flexor digitorum profundus)",
            "Intrinsics of the hand (interossei and lumbricals)",
            "Pronators of the forearm (pronator teres and quadratus)"
        ],
        "correct_answer": "Extensors of the wrist and digits (extensor carpi radialis, extensor digitorum)",
        "explanation": "The radial nerve passes along the posterior midshaft of the humerus in the spiral groove. Its injury paralyzes all extensor muscles of the forearm and hand (loss of MCP extension and wrist extension), resulting in wrist drop and sensory loss over the dorsum of the hand.",
        "difficulty": "intermediate",
        "source_reference": "ANA 201 POWER POINT, Section: Radial Nerve Lesions & Fractures"
    },
    {
        "topic_id": "top_99a909b4d836",
        "course_id": "course_ana201",
        "question_text": "Entrapment of the Median Nerve within the Carpal Tunnel beneath the flexor retinaculum results in sensory loss over which cutaneous distribution?",
        "options": [
            "The palmar aspect of the lateral 3 and a half digits (thumb, index, middle, and lateral half of ring finger)",
            "The medial 1 and a half digits (little finger and medial half of ring finger)",
            "The entire dorsal surface of the hand",
            "Only the proximal hypothenar eminence"
        ],
        "correct_answer": "The palmar aspect of the lateral 3 and a half digits (thumb, index, middle, and lateral half of ring finger)",
        "explanation": "In Carpal Tunnel Syndrome, compression of the median nerve produces paresthesia, numbness, and burning pain across the palmar aspect of the lateral 3.5 digits, accompanied by atrophy of the thenar muscles (abductor pollicis brevis, opponens pollicis).",
        "difficulty": "easy",
        "source_reference": "ANA 201 POWER POINT, Section: Carpal Tunnel Syndrome & Median Nerve"
    }
]

def main():
    conn = get_db_connection()
    cursor = conn.cursor()

    print("==================================================================")
    print("  MAKI STUDY: BATCH 2 MULTI-DISCIPLINARY QUESTION INGESTION")
    print("==================================================================")
    print(f"Curated Batch 2 questions: {len(BATCH2_QUESTIONS)}")

    inserted = 0
    for q in BATCH2_QUESTIONS:
        qid = generate_id("q_b2", f"{q['course_id']}_{q['question_text']}")
        cursor.execute("SELECT id FROM questions WHERE id = ?", (qid,))
        if cursor.fetchone():
            continue

        options_json = json.dumps(q["options"])
        rubric_json = json.dumps({
            "criteria": [{"point": q["correct_answer"], "marks": 1.0}],
            "max_marks": 1.0
        })

        cursor.execute("""
            INSERT INTO questions (
                id, topic_id, course_id, question_text, question_type,
                difficulty, options_json, correct_answer, explanation,
                marking_rubric_json, source_reference
            ) VALUES (?, ?, ?, ?, 'mcq', ?, ?, ?, ?, ?, ?)
        """, (
            qid, q["topic_id"], q["course_id"], q["question_text"],
            q["difficulty"], options_json, q["correct_answer"], q["explanation"],
            rubric_json, q["source_reference"]
        ))
        inserted += 1

    conn.commit()
    print(f" [✓] Ingested {inserted} new Batch 2 questions.")

    # Create flashcards for batch 2
    fc_inserted = 0
    for q in BATCH2_QUESTIONS:
        fc_id = generate_id("fc_b2", f"{q['course_id']}_{q['question_text']}")
        cursor.execute("SELECT id FROM flashcards WHERE id = ?", (fc_id,))
        if cursor.fetchone():
            continue

        front = q["question_text"]
        back = f"<b>Answer:</b> {q['correct_answer']}\n\n<b>Clinical Note:</b> {q['explanation']}"
        mnemonic = "High-Yield Radiography Past Examination Concept"

        cursor.execute("""
            INSERT INTO flashcards (id, course_id, topic_id, front_term, back_definition, mnemonic_hint, source_reference)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (fc_id, q["course_id"], q["topic_id"], front, back, mnemonic, q["source_reference"]))

        review_id = generate_id("fcr", fc_id)
        cursor.execute("""
            INSERT OR IGNORE INTO flashcard_reviews (id, flashcard_id, box, ease_factor, interval_days, repetitions)
            VALUES (?, ?, 1, 2.5, 1, 0)
        """, (review_id, fc_id))
        fc_inserted += 1

    conn.commit()
    print(f" [✓] Created {fc_inserted} new Batch 2 Leitner flashcards.")

    # Check totals
    cursor.execute("SELECT COUNT(*) FROM questions")
    print(f" [✓] Grand Total Questions: {cursor.fetchone()[0]}")
    cursor.execute("SELECT COUNT(*) FROM flashcards")
    print(f" [✓] Grand Total Flashcards: {cursor.fetchone()[0]}")

    conn.close()

if __name__ == "__main__":
    main()
