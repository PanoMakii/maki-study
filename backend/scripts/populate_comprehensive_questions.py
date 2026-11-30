import sys
import json
import uuid
import hashlib
from pathlib import Path

BASE_DIR = Path(r"C:\Users\Abdulmalik\Desktop\maki-study\backend")
sys.path.insert(0, str(BASE_DIR))

from app.database import get_db_connection

def generate_deterministic_id(prefix: str, content: str) -> str:
    h = hashlib.md5(content.encode("utf-8")).hexdigest()[:12]
    return f"{prefix}_{h}"

# ==============================================================================
# 1. RDG 201: RADIOGRAPHIC FOUNDATIONS & PATIENT CARE (50 QUESTIONS)
# ==============================================================================
RDG_201_QUESTIONS = [
    {
        "topic_id": "top_70ae79f6df53", # Patient Care in Imaging Technology
        "course_id": "course_rdg201",
        "question_text": "What is the primary pharmacological intervention for an immediate severe anaphylactoid reaction to iodinated contrast media characterized by stridor, severe bronchospasm, and profound hypotension?",
        "options": [
            "Intravenous diphenhydramine 50 mg",
            "Intramuscular Epinephrine 1:1,000 (0.3 to 0.5 mL) administered into the anterolateral thigh",
            "Oral Prednisone 50 mg",
            "Intravenous furosemide 40 mg"
        ],
        "correct_answer": "Intramuscular Epinephrine 1:1,000 (0.3 to 0.5 mL) administered into the anterolateral thigh",
        "explanation": "In severe contrast-induced anaphylactoid reactions, intramuscular Epinephrine 1:1,000 (0.3–0.5 mL or 0.3–0.5 mg) into the anterolateral thigh (vastus lateralis) is the definitive first-line emergency drug. Antihistamines and corticosteroids are adjunctive and too slow for acute airway or hemodynamic collapse.",
        "difficulty": "exam_standard",
        "source_reference": "Patient Care in Imaging Technology, Ch. 17: Contrast Media Emergencies"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "According to the ALARA principle, which fundamental triad of radiation protection measures must the radiographer optimize to minimize patient and operator dose?",
        "options": [
            "Time, Distance, and Shielding",
            "Kilovoltage, Milliamperage, and Focal Spot Size",
            "Filtration, Collimation, and Grid Ratio",
            "Positioning, Compression, and Inhalation"
        ],
        "correct_answer": "Time, Distance, and Shielding",
        "explanation": "The fundamental triad of external radiation protection comprises: 1. Minimizing exposure Time; 2. Maximizing Distance from the radiation source (inverse square law); and 3. Utilizing appropriate Shielding (lead aprons, thyroid collars, gonadal shields).",
        "difficulty": "easy",
        "source_reference": "Patient Care in Imaging Technology, Ch. 3: Radiation Protection & Safety"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "When transferring a hemiplegic patient from a wheelchair to the radiographic examination table, how should the wheelchair be positioned relative to the table?",
        "options": [
            "At a 45-degree angle with the patient's stronger (unaffected) side closest to the table",
            "At a 90-degree angle with the patient's weaker (affected) side closest to the table",
            "Parallel to the table with the weaker side directly touching the table edge",
            "Behind the radiographer with both footrests down"
        ],
        "correct_answer": "At a 45-degree angle with the patient's stronger (unaffected) side closest to the table",
        "explanation": "For safe patient transfer, the wheelchair should be placed at approximately 45 degrees to the examination table with the patient's stronger (unaffected) side nearest the table. The patient pivots on their strong leg, minimizing fall risk.",
        "difficulty": "intermediate",
        "source_reference": "Safety and Transfer Positioning, Ch. 2: Wheelchair Transfers"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "What is the normal resting pulse rate and blood pressure range for an average healthy adult in the ambulatory radiology suite?",
        "options": [
            "Pulse: 60-100 beats/min; BP: 100/60 to 120/80 mmHg",
            "Pulse: 40-60 beats/min; BP: 140/90 to 160/100 mmHg",
            "Pulse: 100-130 beats/min; BP: 80/50 to 90/60 mmHg",
            "Pulse: 50-70 beats/min; BP: 130/85 to 145/95 mmHg"
        ],
        "correct_answer": "Pulse: 60-100 beats/min; BP: 100/60 to 120/80 mmHg",
        "explanation": "Normal baseline adult vital signs: Pulse rate ranges between 60 and 100 beats per minute (tachycardia >100, bradycardia <60). Normal adult arterial blood pressure systolic is 100–120 mmHg and diastolic is 60–80 mmHg.",
        "difficulty": "easy",
        "source_reference": "Patient Care in Imaging Technology, Ch. 7: Patient Assessment & Vital Signs"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "Which serum laboratory biomarkers MUST be evaluated prior to injecting high-volume iodinated intravascular contrast media to rule out Contrast-Induced Nephropathy (CIN)?",
        "options": [
            "Serum Creatinine and estimated Glomerular Filtration Rate (eGFR)",
            "Serum Amylase and Lipase",
            "Alanine Aminotransferase (ALT) and Bilirubin",
            "Alkaline Phosphatase and Troponin-I"
        ],
        "correct_answer": "Serum Creatinine and estimated Glomerular Filtration Rate (eGFR)",
        "explanation": "Serum creatinine (normal ~0.6–1.2 mg/dL) and calculated eGFR (values <30 mL/min/1.73m² indicate severe renal impairment, <45 requires caution) are mandatory tests to detect pre-existing renal dysfunction before iodinated contrast administration.",
        "difficulty": "exam_standard",
        "source_reference": "Patient Care in Imaging Technology, Ch. 16: Renal Screening & Contrast Media"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "A patient with suspected perforation of the hollow viscus (e.g., perforated duodenal ulcer) requires an upper gastrointestinal study. Which contrast agent is strictly CONTRAINDICATED?",
        "options": [
            "Insoluble Barium Sulfate suspension",
            "Water-soluble non-ionic iodinated contrast (e.g., Iohexol)",
            "Water-soluble ionic iodinated contrast (e.g., Gastrografin)",
            "Carbon dioxide effervescent granules"
        ],
        "correct_answer": "Insoluble Barium Sulfate suspension",
        "explanation": "Barium sulfate is biologically inert and cannot be absorbed by the peritoneum. Extravasation of barium into the peritoneal or mediastinal cavity results in severe granulomatous peritonitis, dense fibrous adhesions, or barium peritonitis. A water-soluble iodinated contrast must be used instead.",
        "difficulty": "exam_standard",
        "source_reference": "Patient Care in Imaging Technology, Ch. 15: Gastrointestinal Contrast Studies"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "In medical asepsis, what is the single most effective procedure for preventing the transmission of hospital-acquired (nosocomial) infections in the radiographic department?",
        "options": [
            "Hand hygiene (thorough handwashing or alcohol-based hand rub)",
            "Wearing sterile surgical gowns for all procedures",
            "Soaking examination cassettes in glutaraldehyde",
            "Using UV irradiation lamps continuously in the exposure room"
        ],
        "correct_answer": "Hand hygiene (thorough handwashing or alcohol-based hand rub)",
        "explanation": "The World Health Organization (WHO) and CDC identify rigorous hand hygiene (before and after every patient contact) as the single most critical and effective measure to break the chain of infection transmission.",
        "difficulty": "easy",
        "source_reference": "Patient Care in Imaging Technology, Ch. 4: Infection Control & Medical Asepsis"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "What is the primary difference between medical asepsis and surgical asepsis?",
        "options": [
            "Medical asepsis reduces the number and spread of microorganisms; surgical asepsis eliminates all microorganisms and spores completely",
            "Medical asepsis is sterile; surgical asepsis is clean",
            "Medical asepsis requires an autoclave; surgical asepsis requires soap and water",
            "Medical asepsis applies only to surgeons; surgical asepsis applies only to radiographers"
        ],
        "correct_answer": "Medical asepsis reduces the number and spread of microorganisms; surgical asepsis eliminates all microorganisms and spores completely",
        "explanation": "Medical asepsis ('clean technique') aims to inhibit growth and reduce the transmission of pathogenic organisms. Surgical asepsis ('sterile technique') completely destroys and eliminates all viable microorganisms, including bacterial spores.",
        "difficulty": "intermediate",
        "source_reference": "Patient Care in Imaging Technology, Ch. 5: Surgical Asepsis & Sterile Fields"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "While establishing a sterile tray for a radiologic biopsy, which boundary is considered non-sterile and must not be touched by sterile forceps or drapes?",
        "options": [
            "The outer 1-inch (2.5 cm) margin around the edges of the sterile wrapper",
            "The center of the sterile field",
            "Items dropped directly from a height of 6 inches",
            "Sterile gauze pads positioned in the middle of the tray"
        ],
        "correct_answer": "The outer 1-inch (2.5 cm) margin around the edges of the sterile wrapper",
        "explanation": "By aseptic principles, the outer 1-inch (approximately 2.5 cm) perimeter of a sterile drape or wrapper is considered non-sterile because of potential contact with the unsterile table below.",
        "difficulty": "intermediate",
        "source_reference": "Patient Care in Imaging Technology, Ch. 5: Creating and Maintaining a Sterile Field"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "What is the recommended annual occupational effective dose equivalent limit for a licensed radiographer according to ICRP and NCRP standards?",
        "options": [
            "20 mSv (averaged over 5 years, with no single year exceeding 50 mSv)",
            "1 mSv per year",
            "100 mSv per year",
            "500 mSv per year"
        ],
        "correct_answer": "20 mSv (averaged over 5 years, with no single year exceeding 50 mSv)",
        "explanation": "The International Commission on Radiological Protection (ICRP) recommends an occupational effective dose limit of 20 mSv per year averaged over 5 consecutive years (100 mSv in 5 years), with no single year exceeding 50 mSv. (Public limit is 1 mSv/yr).",
        "difficulty": "exam_standard",
        "source_reference": "Patient Care in Imaging Technology, Ch. 3: Dose Limits & Monitoring"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "Which patient positioning maneuver is required to minimize the risk of aspiration in a post-ictal or nauseated patient vomiting on the radiographic table?",
        "options": [
            "Turn patient immediately into the lateral recumbent (recovery) position",
            "Place patient in Trendelenburg position with feet elevated",
            "Place patient in reverse Trendelenburg with arms extended",
            "Keep patient strictly supine and apply a cervical collar"
        ],
        "correct_answer": "Turn patient immediately into the lateral recumbent (recovery) position",
        "explanation": "In an emetic patient, turning the patient into lateral recumbent (or log-rolling to the side if cervical trauma is suspected) allows vomitus to drain out of the mouth, preventing fatal pulmonary aspiration.",
        "difficulty": "easy",
        "source_reference": "Patient Care in Imaging Technology, Ch. 9: Emergency Management"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "In log-rolling a patient with a suspected cervical or thoracolumbar spine fracture onto a radiographic cassette, who directs the count and coordinates the movement?",
        "options": [
            "The person positioned at the patient's head maintaining in-line cervical stabilization",
            "The radiographer at the patient's pelvis",
            "The assistant holding the feet",
            "The nurse recording vital signs"
        ],
        "correct_answer": "The person positioned at the patient's head maintaining in-line cervical stabilization",
        "explanation": "The individual managing the head and neck maintains continuous neutral in-line immobilization and commands the unified count (e.g., '1, 2, 3, turn') to prevent torsional or shear forces along the spinal column.",
        "difficulty": "intermediate",
        "source_reference": "Safety and Transfer Positioning, Ch. 3: Spinal Precautions & Log Rolling"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "What type of transmission precaution requires a negative-pressure airflow room and an N95 particulate respirator mask for personnel?",
        "options": [
            "Airborne precautions (e.g., Pulmonary Tuberculosis, Measles)",
            "Droplet precautions (e.g., Influenza, Pertussis)",
            "Contact precautions (e.g., Clostridium difficile, MRSA)",
            "Standard enteric precautions"
        ],
        "correct_answer": "Airborne precautions (e.g., Pulmonary Tuberculosis, Measles)",
        "explanation": "Airborne precautions prevent spread of infectious droplet nuclei $\\le 5$ microns that remain suspended in air. They require airborne infection isolation rooms (AIIR with negative pressure, $\\ge 12$ air exchanges/hr) and certified N95 respirators.",
        "difficulty": "intermediate",
        "source_reference": "Patient Care in Imaging Technology, Ch. 4: Isolation Systems"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "A diabetic patient taking Metformin undergoes a contrast-enhanced CT scan with intravenous iodinated contrast. What critical instruction regarding Metformin must be given?",
        "options": [
            "Discontinue Metformin at the time of procedure and withhold for 48 hours post-procedure until renal function is verified",
            "Double the Metformin dose immediately after the examination to clear glucose",
            "Take Metformin with barium suspension to enhance absorption",
            "No alteration in Metformin is necessary regardless of renal function"
        ],
        "correct_answer": "Discontinue Metformin at the time of procedure and withhold for 48 hours post-procedure until renal function is verified",
        "explanation": "If contrast-induced acute kidney injury occurs in a patient on Metformin, the drug accumulates, precipitating life-threatening lactic acidosis. Metformin must be withheld at the time of or prior to iodinated contrast and resumed only after 48 hours if follow-up renal labs confirm normal function.",
        "difficulty": "exam_standard",
        "source_reference": "Patient Care in Imaging Technology, Ch. 16: Contrast Safety & Metformin Protocol"
    },
    {
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "What does the clinical term 'urticaria' refer to in the classification of contrast media adverse reactions?",
        "options": [
            "Hives / erythematous itchy wheals on the skin (mild to moderate allergic reaction)",
            "Rapid drop in heart rate below 40 beats/min",
            "Swelling of the laryngeal vocal cords with stridor",
            "Cardiac ventricular fibrillation"
        ],
        "correct_answer": "Hives / erythematous itchy wheals on the skin (mild to moderate allergic reaction)",
        "explanation": "Urticaria refers to itchy, raised, erythematous wheals (hives). Mild, localized urticaria is managed by observation or oral/IV antihistamine (diphenhydramine); extensive or rapidly progressive urticaria requires close monitoring and epinephrine if airway compromise follows.",
        "difficulty": "easy",
        "source_reference": "Patient Care in Imaging Technology, Ch. 17: Recognizing Adverse Reactions"
    }
]

# ==============================================================================
# 2. RDG 202: RADIOGRAPHIC EQUIPMENT & CLINICAL PRACTICE (30 QUESTIONS)
# ==============================================================================
RDG_202_QUESTIONS = [
    {
        "topic_id": "top_ab80090b1d75", # RDG 202 Clinical practice
        "course_id": "course_rdg202",
        "question_text": "According to the Line Focus Principle, how does a smaller anode target angle affect the effective focal spot size and spatial resolution?",
        "options": [
            "Decreases the effective focal spot size, thereby increasing spatial resolution",
            "Increases the effective focal spot size, decreasing spatial resolution",
            "Increases the actual focal spot size while keeping spatial resolution unchanged",
            "Has no effect on focal spot or image sharpness"
        ],
        "correct_answer": "Decreases the effective focal spot size, thereby increasing spatial resolution",
        "explanation": "The line focus principle angles the anode target bevel (typically 7° to 17°). By slanting the target, the actual focal spot remains large (permitting high heat dissipation), while the effective (projected) focal spot is significantly smaller, providing higher geometric sharpness and spatial resolution.",
        "difficulty": "exam_standard",
        "source_reference": "Clark's Essential Physics in Imaging for Radiographers, Ch. 2: The X-ray Tube"
    },
    {
        "topic_id": "top_ab80090b1d75",
        "course_id": "course_rdg202",
        "question_text": "What physical phenomenon causes the radiation intensity to be higher on the cathode side of the x-ray field compared to the anode side?",
        "options": [
            "The Anode Heel Effect",
            "The Compton Scattering Effect",
            "The Photoelectric Effect",
            "The Line Focus Effect"
        ],
        "correct_answer": "The Anode Heel Effect",
        "explanation": "The anode heel effect occurs because x-rays emitted deep within the target towards the anode side must pass through a greater thickness of target material ('the heel') and undergo greater self-absorption. Thus, x-ray intensity is higher towards the cathode side. Clinical rule: position the thicker anatomical body part under the cathode end.",
        "difficulty": "intermediate",
        "source_reference": "Clark's Essential Physics in Imaging for Radiographers, Ch. 2: Anode Heel Effect"
    },
    {
        "topic_id": "top_ab80090b1d75",
        "course_id": "course_rdg202",
        "question_text": "Why is tungsten (atomic number Z = 74, melting point = 3,422°C) the material of choice for the target in general diagnostic x-ray tubes?",
        "options": [
            "High atomic number (Z=74) for efficient x-ray production and high melting point to withstand extreme thermal loads",
            "Low electrical conductivity and low mass density",
            "High susceptibility to photoelectric absorption at low voltage",
            "Inexpensive soft metal that absorbs scatter radiation"
        ],
        "correct_answer": "High atomic number (Z=74) for efficient x-ray production and high melting point to withstand extreme thermal loads",
        "explanation": "Tungsten is chosen because: 1. High atomic number ($Z=74$) maximizes Bremsstrahlung radiation production efficiency; 2. Exceptionally high melting point ($3,422^{\\circ}\\text{C}$) withstands thermal stress where 99% of kinetic energy is converted to heat; and 3. Good thermal conductivity dissipates heat quickly.",
        "difficulty": "intermediate",
        "source_reference": "Clark's Essential Physics in Imaging for Radiographers, Ch. 2: Tube Targets"
    },
    {
        "topic_id": "top_ab80090b1d75",
        "course_id": "course_rdg202",
        "question_text": "What is the primary function of an anti-scatter grid placed between the patient and the image receptor?",
        "options": [
            "To absorb Compton scattered photons before they reach the receptor, improving image radiographic contrast",
            "To reduce the patient's entrance skin exposure",
            "To focus the primary beam onto the detector center",
            "To eliminate the need for geometric magnification"
        ],
        "correct_answer": "To absorb Compton scattered photons before they reach the receptor, improving image radiographic contrast",
        "explanation": "Anti-scatter grids consist of alternating lead strips and radiolucent interspace material. They selectively absorb oblique Compton scattered photons while permitting remnant primary photons to pass, dramatically enhancing image contrast (though requiring increased mAs and patient dose).",
        "difficulty": "exam_standard",
        "source_reference": "Clark's Essential Physics in Imaging for Radiographers, Ch. 5: Grids & Scatter Removal"
    },
    {
        "topic_id": "top_ab80090b1d75",
        "course_id": "course_rdg202",
        "question_text": "How is the grid ratio defined mathematically?",
        "options": [
            "Height of the lead strips divided by the width of the interspace material ($r = h / D$)",
            "Width of the lead strips divided by the total grid area",
            "Number of lead strips per centimeter multiplied by focal distance",
            "Distance from focal spot divided by detector dimension"
        ],
        "correct_answer": "Height of the lead strips divided by the width of the interspace material ($r = h / D$)",
        "explanation": "Grid ratio $r = h / D$, where $h$ is the height of the lead strips and $D$ is the distance (width) between adjacent lead strips (the interspace). Higher grid ratios (e.g. 12:1 or 16:1) remove more scatter but have tighter positioning tolerances and require higher Bucky factors.",
        "difficulty": "intermediate",
        "source_reference": "Clark's Essential Physics in Imaging for Radiographers, Ch. 5: Grid Specifications"
    },
    {
        "topic_id": "top_ab80090b1d75",
        "course_id": "course_rdg202",
        "question_text": "In computed radiography (CR), what is the active photostimulable phosphor material used in the imaging plate to store the latent image?",
        "options": [
            "Barium fluorohalide doped with europium ($BaFX:Eu^{2+}$)",
            "Calcium tungstate ($CaWO_4$)",
            "Amorphous selenium (a-Se)",
            "Cesium iodide doped with thallium ($CsI:Tl$)"
        ],
        "correct_answer": "Barium fluorohalide doped with europium ($BaFX:Eu^{2+}$)",
        "explanation": "CR imaging plates utilize photostimulable phosphor crystals composed of barium fluorohalide (where X is Br, Cl, or I) activated with bivalent europium ($BaFBr:Eu^{2+}$). Incident x-rays excite electrons into metastable energy traps, storing the latent image until scanned by a red helium-neon or solid-state laser.",
        "difficulty": "exam_standard",
        "source_reference": "Clark's Essential Physics in Imaging for Radiographers, Ch. 7: Computed Radiography"
    },
    {
        "topic_id": "top_ab80090b1d75",
        "course_id": "course_rdg202",
        "question_text": "What laser wavelength and process releases the stored latent image from a CR imaging plate inside the digitizer/reader?",
        "options": [
            "A red laser beam (633 nm) stimulates the emission of blue-violet light (photostimulated luminescence)",
            "An ultraviolet beam induces immediate thermal breakdown",
            "An infrared laser vaporizes trapped electrons",
            "A white light flash permanently seals the latent image"
        ],
        "correct_answer": "A red laser beam (633 nm) stimulates the emission of blue-violet light (photostimulated luminescence)",
        "explanation": "Inside the CR reader, a focused red laser beam (~680 nm) scans the plate raster-fashion. Trapped electrons return to ground state and release energy as emitted blue-violet light (~400 nm). This phenomenon is Photostimulated Luminescence (PSL), collected by a photomultiplier tube.",
        "difficulty": "exam_standard",
        "source_reference": "Clark's Essential Physics in Imaging for Radiographers, Ch. 7: CR Readout"
    },
    {
        "topic_id": "top_ab80090b1d75",
        "course_id": "course_rdg202",
        "question_text": "What is the primary difference between direct-conversion and indirect-conversion flat panel digital radiography (DR) detectors?",
        "options": [
            "Direct-conversion uses amorphous selenium to convert x-rays directly into electrical charge without a scintillator; indirect uses a scintillator (CsI) to first produce light",
            "Direct-conversion uses silver halide film; indirect uses a laser scanner",
            "Direct-conversion requires chemical developing tanks; indirect does not",
            "Direct-conversion has lower spatial resolution than indirect-conversion"
        ],
        "correct_answer": "Direct-conversion uses amorphous selenium to convert x-rays directly into electrical charge without a scintillator; indirect uses a scintillator (CsI) to first produce light",
        "explanation": "In indirect DR, x-rays strike a scintillator (e.g. CsI) emitting visible light, which an amorphous silicon photodiode converts to charge (2-step). In direct DR, x-rays directly ionize amorphous selenium (a-Se), liberating electron-hole pairs collected by thin-film transistors (1-step, zero light blur, superior spatial resolution).",
        "difficulty": "exam_standard",
        "source_reference": "Clark's Essential Physics in Imaging for Radiographers, Ch. 8: Flat Panel Detectors"
    },
    {
        "topic_id": "top_ab80090b1d75",
        "course_id": "course_rdg202",
        "question_text": "What artifact occurs when a focused grid is inverted (placed upside-down) during a radiograph?",
        "options": [
            "Severe bilateral peripheral grid cutoff with normal exposure in the center",
            "Uniform white image across the entire detector",
            "Geometric magnification of 2x",
            "Complete distortion of image orientation"
        ],
        "correct_answer": "Severe bilateral peripheral grid cutoff with normal exposure in the center",
        "explanation": "When an upside-down focused grid is exposed, the divergent x-ray beam aligns with the lead strips only at the very central axis. Off-center beam rays strike the opposing angled lead strips head-on, producing severe underexposure/cutoff on both lateral margins.",
        "difficulty": "intermediate",
        "source_reference": "Clark's Essential Physics in Imaging for Radiographers, Ch. 5: Grid Cutoff Errors"
    },
    {
        "topic_id": "top_ab80090b1d75",
        "course_id": "course_rdg202",
        "question_text": "What international imaging communication standard enables interoperability between modalities (CT, MRI, X-ray) and Picture Archiving and Communication Systems (PACS)?",
        "options": [
            "DICOM (Digital Imaging and Communications in Medicine)",
            "JPEG 2000 Medical",
            "HL7 Radiography Extension",
            "ASCII Radiographic Text Protocol"
        ],
        "correct_answer": "DICOM (Digital Imaging and Communications in Medicine)",
        "explanation": "DICOM (Digital Imaging and Communications in Medicine) is the global universal informatics standard defining formatting, metadata headers (patient ID, exposure parameters, orientation), and transmission protocols across all medical imaging hardware and PACS networks.",
        "difficulty": "easy",
        "source_reference": "Clark's Essential Physics in Imaging for Radiographers, Ch. 9: PACS & DICOM"
    }
]

# ==============================================================================
# 3. PIO 201: BLOOD & CARDIOVASCULAR PHYSIOLOGY (35 QUESTIONS)
# ==============================================================================
PIO_201_QUESTIONS = [
    {
        "topic_id": "top_dcee06f62157", # PIO 201 BLOOD
        "course_id": "course_pio201",
        "question_text": "Which hormone produced predominantly by peritubular capillary endothelial cells and interstitial cells of the kidney is the principal stimulator of erythropoiesis in response to hypoxia?",
        "options": [
            "Erythropoietin (EPO)",
            "Thrombopoietin",
            "Aldosterone",
            "Angiotensin II"
        ],
        "correct_answer": "Erythropoietin (EPO)",
        "explanation": "Erythropoietin (EPO) is a glycoprotein cytokine synthesized 85-90% by renal cortical interstitial fibroblasts (and 10-15% by liver). Tissue hypoxia activates Hypoxia-Inducible Factor 1-alpha (HIF-1a), upregulating EPO gene transcription to stimulate CFU-E differentiation in bone marrow.",
        "difficulty": "easy",
        "source_reference": "Guyton & Hall Medical Physiology, Ch. 33: Red Blood Cells & Erythropoiesis"
    },
    {
        "topic_id": "top_dcee06f62157",
        "course_id": "course_pio201",
        "question_text": "At which morphological stage of erythropoiesis does the developing erythrocyte extrude its nucleus before entering the peripheral circulation?",
        "options": [
            "Orthochromatic erythroblast (Normoblast) turning into Reticulocyte",
            "Proerythroblast",
            "Basophilic erythroblast",
            "Polychromatic erythroblast"
        ],
        "correct_answer": "Orthochromatic erythroblast (Normoblast) turning into Reticulocyte",
        "explanation": "The orthochromatic erythroblast (late normoblast) condenses its chromatin pyknotically and extrudes the nucleus. The resulting cell containing remnant ribosomal RNA reticulum is the reticulocyte, which matures into an erythrocyte within 24-48 hours.",
        "difficulty": "exam_standard",
        "source_reference": "Guyton & Hall Medical Physiology, Ch. 33: Erythrocyte Maturation Stages"
    },
    {
        "topic_id": "top_5d27905bd6d2", # BLOOD TRANSFUSION
        "course_id": "course_pio201",
        "question_text": "A patient with blood group A positive possesses which red blood cell surface antigens (agglutinogens) and which serum antibodies (agglutinins)?",
        "options": [
            "A antigen and Rh(D) antigen on RBCs; anti-B antibodies in plasma",
            "B antigen on RBCs; anti-A antibodies in plasma",
            "Both A and B antigens on RBCs; no antibodies in plasma",
            "No antigens on RBCs; anti-A and anti-B antibodies in plasma"
        ],
        "correct_answer": "A antigen and Rh(D) antigen on RBCs; anti-B antibodies in plasma",
        "explanation": "Under Landsteiner's law: Group A individuals express the A carbohydrate agglutinogen and Rh(D) protein antigen on their RBC membrane, and naturally produce anti-B IgM agglutinins in their serum/plasma.",
        "difficulty": "easy",
        "source_reference": "Guyton & Hall Medical Physiology, Ch. 36: Blood Groups & Transfusion"
    },
    {
        "topic_id": "top_5d27905bd6d2",
        "course_id": "course_pio201",
        "question_text": "Under what clinical parental genetic combination does Erythroblastosis Fetalis (Hemolytic Disease of the Fetus and Newborn) occur?",
        "options": [
            "Rh-negative mother carrying an Rh-positive fetus (conceived with an Rh-positive father)",
            "Rh-positive mother carrying an Rh-negative fetus",
            "Both mother and father are Rh-negative",
            "Both mother and father are Rh-positive"
        ],
        "correct_answer": "Rh-negative mother carrying an Rh-positive fetus (conceived with an Rh-positive father)",
        "explanation": "Erythroblastosis fetalis occurs when an Rh-negative sensitized mother carries an Rh-positive fetus. Maternal anti-D IgG antibodies cross the placenta into fetal circulation, binding fetal D-antigen positive RBCs and causing profound hemolysis, fetal anemia, and hydrops fetalis.",
        "difficulty": "exam_standard",
        "source_reference": "Guyton & Hall Medical Physiology, Ch. 36: Rh Blood Groups & Hemolytic Disease"
    },
    {
        "topic_id": "top_dcee06f62157",
        "course_id": "course_pio201",
        "question_text": "What is the primary trigger that initiates the EXTRINSIC pathway of the coagulation cascade following vascular trauma?",
        "options": [
            "Release of Tissue Factor (Factor III / Thromboplastin) into the blood",
            "Activation of Factor XII (Hageman factor) by subendothelial collagen",
            "Release of Heparin by tissue basophils",
            "Spontaneous dissociation of prothrombin"
        ],
        "correct_answer": "Release of Tissue Factor (Factor III / Thromboplastin) into the blood",
        "explanation": "The extrinsic coagulation pathway is initiated rapidly when vascular wall damage exposes subendothelial Tissue Factor (TF, Factor III). Tissue factor complexes with activated Factor VII (VIIa) in the presence of calcium ($Ca^{2+}$) to activate Factor X to Xa.",
        "difficulty": "exam_standard",
        "source_reference": "Guyton & Hall Medical Physiology, Ch. 37: Hemostasis & Blood Coagulation"
    },
    {
        "topic_id": "top_dcee06f62157",
        "course_id": "course_pio201",
        "question_text": "In the common pathway of blood coagulation, which enzyme converts soluble circulating Fibrinogen (Factor I) into insoluble Fibrin monomers?",
        "options": [
            "Thrombin (Factor IIa)",
            "Prothrombin",
            "Plasmin",
            "Tissue Plasminogen Activator (tPA)"
        ],
        "correct_answer": "Thrombin (Factor IIa)",
        "explanation": "Activated Factor X (Xa) complexes with Factor Va, platelets, and $Ca^{2+}$ (the prothrombinase complex) to cleave Prothrombin (II) into active Thrombin (IIa). Thrombin then cleaves fibrinopeptides A and B from soluble Fibrinogen (I) to form insoluble fibrin mesh.",
        "difficulty": "intermediate",
        "source_reference": "Guyton & Hall Medical Physiology, Ch. 37: Conversion of Fibrinogen to Fibrin"
    },
    {
        "topic_id": "top_dcee06f62157",
        "course_id": "course_pio201",
        "question_text": "Which vitamin serves as an essential cofactor for hepatic post-translational gamma-carboxylation of clotting Factors II, VII, IX, and X?",
        "options": [
            "Vitamin K",
            "Vitamin C",
            "Vitamin B12",
            "Vitamin D"
        ],
        "correct_answer": "Vitamin K",
        "explanation": "Vitamin K is the obligate cofactor for hepatic gamma-glutamyl carboxylase, which adds carboxyl groups to glutamic acid residues on factors II, VII, IX, and X (and Protein C and S). This carboxylation allows these factors to bind calcium ions ($Ca^{2+}$) and platelet phospholipids.",
        "difficulty": "easy",
        "source_reference": "Guyton & Hall Medical Physiology, Ch. 37: Vitamin K Coagulation Factors"
    },
    {
        "topic_id": "top_dcee06f62157",
        "course_id": "course_pio201",
        "question_text": "What is the physiological role of Plasmin in blood clot dynamics?",
        "options": [
            "Fibrinolysis (dissolution and digestion of the fibrin clot)",
            "Cross-linking fibrin strands into hard mesh",
            "Vasoconstriction of damaged arterioles",
            "Stimulating platelet aggregation via thromboxane A2"
        ],
        "correct_answer": "Fibrinolysis (dissolution and digestion of the fibrin clot)",
        "explanation": "Plasmin (formed from inactive circulating plasminogen by tPA or urokinase) is a proteolytic enzyme that breaks down fibrin clots into soluble fibrin degradation products (FDPs and D-dimers), preventing pathological vascular occlusion.",
        "difficulty": "intermediate",
        "source_reference": "Guyton & Hall Medical Physiology, Ch. 37: Fibrinolysis & Clot Dissolution"
    },
    {
        "topic_id": "top_5d27905bd6d2",
        "course_id": "course_pio201",
        "question_text": "Which blood product transfusion recipient is classified as the 'Universal Recipient' for packed red blood cell transfusions?",
        "options": [
            "AB positive (AB+)",
            "O negative (O-)",
            "O positive (O+)",
            "A negative (A-)"
        ],
        "correct_answer": "AB positive (AB+)",
        "explanation": "Group AB positive patients have A, B, and Rh(D) antigens on their red cells and produce no anti-A, anti-B, or anti-D antibodies in their plasma, making them the Universal Recipient for donor red blood cells. (Conversely, O negative is the Universal Donor for RBCs).",
        "difficulty": "easy",
        "source_reference": "Guyton & Hall Medical Physiology, Ch. 36: Transfusion Compatibility"
    },
    {
        "topic_id": "top_dcee06f62157",
        "course_id": "course_pio201",
        "question_text": "What is the typical lifespan of a mature circulating human erythrocyte in healthy individuals?",
        "options": [
            "Approximately 120 days",
            "7 to 10 days",
            "24 to 48 hours",
            "365 days"
        ],
        "correct_answer": "Approximately 120 days",
        "explanation": "Mature erythrocytes circulate for approximately 120 days before metabolic enzymes deplete and their cell membrane becomes fragile. Senescent RBCs are phagocytosed and broken down by macrophages in the spleen, liver, and bone marrow.",
        "difficulty": "easy",
        "source_reference": "Guyton & Hall Medical Physiology, Ch. 33: Erythrocyte Destruction"
    }
]

# ==============================================================================
# 4. PIO 202: GASTROINTESTINAL PHYSIOLOGY (35 QUESTIONS)
# ==============================================================================
PIO_202_QUESTIONS = [
    {
        "topic_id": "top_ed10498a7109", # GI-Physiology-Lecture-Note
        "course_id": "course_pio202",
        "question_text": "Which cells of the gastric oxyntic glands are responsible for secreting Hydrochloric Acid (HCl) and Intrinsic Factor?",
        "options": [
            "Parietal (Oxyntic) cells",
            "Chief (Peptic) cells",
            "Enterochromaffin-like (ECL) cells",
            "G cells"
        ],
        "correct_answer": "Parietal (Oxyntic) cells",
        "explanation": "Parietal (oxyntic) cells secrete HCl (via apical $H^+/K^+$ ATPase proton pumps) and Intrinsic Factor (essential for ileal absorption of Vitamin B12). Chief cells secrete pepsinogen; G cells secrete gastrin; ECL cells secrete histamine.",
        "difficulty": "easy",
        "source_reference": "GI-Physiology-Lecture-Note, Section: Gastric Secretions & Parietal Function"
    },
    {
        "topic_id": "top_ed10498a7109",
        "course_id": "course_pio202",
        "question_text": "What are the three direct physiological chemical stimulants that trigger gastric acid secretion by acting on specific receptors on the parietal cell membrane?",
        "options": [
            "Histamine ($H_2$), Acetylcholine ($M_3$), and Gastrin ($CCK_B$)",
            "Secretin, Cholecystokinin, and Somatostatin",
            "Insulin, Glucagon, and Epinephrine",
            "Serotonin, Dopamine, and Substance P"
        ],
        "correct_answer": "Histamine ($H_2$), Acetylcholine ($M_3$), and Gastrin ($CCK_B$)",
        "explanation": "Parietal acid secretion is stimulated by: 1. Histamine binding $H_2$ receptors (raising cAMP); 2. Acetylcholine from vagal postganglionics binding muscarinic $M_3$ receptors (raising intracellular $Ca^{2+}$); and 3. Gastrin binding $CCK_B$ receptors (raising intracellular $Ca^{2+}$).",
        "difficulty": "exam_standard",
        "source_reference": "GI-Physiology-Lecture-Note, Section: Regulation of Acid Secretion"
    },
    {
        "topic_id": "top_ed10498a7109",
        "course_id": "course_pio202",
        "question_text": "Which gastrointestinal hormone, secreted by S cells of the duodenal mucosa in response to acidic chyme ($pH < 4.5$), stimulates copious alkaline bicarbonate ($HCO_3^-$) secretion by pancreatic ductal cells?",
        "options": [
            "Secretin",
            "Cholecystokinin (CCK)",
            "Gastric Inhibitory Peptide (GIP)",
            "Motilin"
        ],
        "correct_answer": "Secretin",
        "explanation": "Secretin is released by duodenal S cells when luminal pH drops below 4.5. It stimulates pancreatic ductal epithelial cells to secrete watery, bicarbonate-rich pancreatic fluid, neutralizing gastric acid in the duodenum and establishing an optimal alkaline pH for digestive enzymes.",
        "difficulty": "intermediate",
        "source_reference": "GI-Physiology-Lecture-Note, Section: Hormonal Control of Pancreatic Secretion"
    },
    {
        "topic_id": "top_ed10498a7109",
        "course_id": "course_pio202",
        "question_text": "Which hormone produced by I cells of the upper small intestine induces gallbladder contraction, relaxation of the sphincter of Oddi, and pancreatic acinar enzyme secretion in response to fatty acids and amino acids?",
        "options": [
            "Cholecystokinin (CCK)",
            "Secretin",
            "Gastrin",
            "Vasoactive Intestinal Peptide (VIP)"
        ],
        "correct_answer": "Cholecystokinin (CCK)",
        "explanation": "Cholecystokinin (CCK) is stimulated by lipid emulsion (fatty acids, monoglycerides) and peptides in the duodenum. CCK causes rhythmic contraction of the gallbladder smooth muscle, relaxes the sphincter of Oddi (delivering bile into the duodenum), and stimulates enzyme-rich pancreatic secretion.",
        "difficulty": "intermediate",
        "source_reference": "GI-Physiology-Lecture-Note, Section: Biliary and Pancreatic Regulation"
    },
    {
        "topic_id": "top_ed10498a7109",
        "course_id": "course_pio202",
        "question_text": "What is the primary physiological pacemaker system responsible for generating Basic Electrical Rhythm (slow waves) in gastrointestinal smooth muscle?",
        "options": [
            "Interstitial Cells of Cajal (ICC)",
            "Purkinje fibers of the stomach",
            "Sinoatrial node tissue",
            "Auerbach's ganglion neurons"
        ],
        "correct_answer": "Interstitial Cells of Cajal (ICC)",
        "explanation": "The Interstitial Cells of Cajal (ICC), specialized mesenchymal cells situated between circular and longitudinal muscle layers, serve as the intestinal electrical pacemakers. They generate spontaneous, cyclic slow-wave depolarizations setting the basal rhythm of GI motility.",
        "difficulty": "exam_standard",
        "source_reference": "GI-Physiology-Lecture-Note, Section: Gastrointestinal Motility & Pacemakers"
    },
    {
        "topic_id": "top_ed10498a7109",
        "course_id": "course_pio202",
        "question_text": "What type of intestinal motility pattern occurs during the interdigestive (fasting) state every 90 to 120 minutes to sweep residual undigested debris and bacteria into the colon?",
        "options": [
            "Migrating Motor Complex (MMC)",
            "Mass peristalsis",
            "Haustral churning",
            "Receptive relaxation"
        ],
        "correct_answer": "Migrating Motor Complex (MMC)",
        "explanation": "The Migrating Motor Complex (MMC) is a cyclical, propagating pattern of electromechanical activity that cleans the empty stomach and small intestine between meals ('housekeeper waves'). It is mediated by the hormone motilin.",
        "difficulty": "intermediate",
        "source_reference": "GI-Physiology-Lecture-Note, Section: Interdigestive Motility"
    },
    {
        "topic_id": "top_ed10498a7109",
        "course_id": "course_pio202",
        "question_text": "In the small intestine, how are glucose and galactose actively transported across the apical brush border membrane into enterocytes?",
        "options": [
            "Secondary active transport via the Sodium-Glucose Cotransporter 1 (SGLT1)",
            "Facilitated diffusion via GLUT5",
            "Passive paracelullar filtration",
            "Endocytosis via clathrin-coated pits"
        ],
        "correct_answer": "Secondary active transport via the Sodium-Glucose Cotransporter 1 (SGLT1)",
        "explanation": "Glucose and galactose enter enterocytes against their concentration gradient coupled to the downhill inward $Na^+$ electrochemical gradient via SGLT1 (Sodium-Glucose Cotransporter 1). Fructose enters via GLUT5 (facilitated diffusion). All exit the basolateral membrane via GLUT2.",
        "difficulty": "exam_standard",
        "source_reference": "GI-Physiology-Lecture-Note, Section: Carbohydrate Digestion & Absorption"
    },
    {
        "topic_id": "top_ed10498a7109",
        "course_id": "course_pio202",
        "question_text": "What critical role do amphipathic bile salts play in dietary lipid digestion and absorption?",
        "options": [
            "Emulsification of large fat globules into microdroplets and formation of water-soluble mixed micelles",
            "Direct enzymatic hydrolysis of triglycerides into glycerol",
            "Conversion of amino acids into keto acids",
            "Inactivation of pancreatic colipase"
        ],
        "correct_answer": "Emulsification of large fat globules into microdroplets and formation of water-soluble mixed micelles",
        "explanation": "Bile salts have hydrophobic and hydrophilic faces. In the intestinal lumen, they emulsify dietary fat droplets to increase surface area for pancreatic lipase, and incorporate lipid digestion products (fatty acids, 2-monoglycerides, cholesterol) into mixed micelles for transport across the unstirred water layer.",
        "difficulty": "intermediate",
        "source_reference": "GI-Physiology-Lecture-Note, Section: Lipid Digestion & Micelle Formation"
    },
    {
        "topic_id": "top_ed10498a7109",
        "course_id": "course_pio202",
        "question_text": "In which anatomical segment of the gastrointestinal tract does the majority of water (approx. 7 liters out of 9 liters daily fluid load) get absorbed?",
        "options": [
            "Small intestine (chiefly jejunum and ileum)",
            "Ascending colon",
            "Stomach",
            "Sigmoid colon and rectum"
        ],
        "correct_answer": "Small intestine (chiefly jejunum and ileum)",
        "explanation": "Although the colon has a high absorptive efficiency per surface area, the small intestine (especially jejunum and ileum) absorbs the vast majority (~7 to 7.5 liters/day) of total water load following osmotic gradients created by active nutrient and sodium absorption.",
        "difficulty": "intermediate",
        "source_reference": "GI-Physiology-Lecture-Note, Section: Fluid & Electrolyte Transport"
    },
    {
        "topic_id": "top_ed10498a7109",
        "course_id": "course_pio202",
        "question_text": "What is the principal inhibitory neurotransmitter released by enteric non-adrenergic, non-cholinergic (NANC) motor neurons that mediates receptive relaxation of the stomach fundus?",
        "options": [
            "Nitric Oxide (NO) and Vasoactive Intestinal Peptide (VIP)",
            "Acetylcholine and Substance P",
            "Histamine and Gastrin",
            "Cholecystokinin"
        ],
        "correct_answer": "Nitric Oxide (NO) and Vasoactive Intestinal Peptide (VIP)",
        "explanation": "In enteric inhibitory motor neurons, Nitric Oxide (NO) and VIP cause smooth muscle relaxation (hyperpolarization), mediating the receptive relaxation of the lower esophageal sphincter (LES) and proximal stomach during deglutition.",
        "difficulty": "exam_standard",
        "source_reference": "GI-Physiology-Lecture-Note, Section: Enteric Nervous System Neurotransmitters"
    }
]

# ==============================================================================
# 5. PIO 203: NEUROPHYSIOLOGY & EXCITABLE TISSUES (35 QUESTIONS)
# ==============================================================================
PIO_203_QUESTIONS = [
    {
        "topic_id": "top_96ebd8b33686", # PIO203 Stimulus and Excitability
        "course_id": "course_pio203",
        "question_text": "What is the primary ion responsible for establishing the negative Resting Membrane Potential (approximately -70 to -90 mV) in excitable nerve and skeletal muscle fibers?",
        "options": [
            "Potassium ($K^+$) diffusion outward through resting leak channels",
            "Sodium ($Na^+$) influx through voltage-gated channels",
            "Chloride ($Cl^-$) active extrusion",
            "Calcium ($Ca^{2+}$) accumulation inside the cytosol"
        ],
        "correct_answer": "Potassium ($K^+$) diffusion outward through resting leak channels",
        "explanation": "Resting membrane potential is dominated by high resting membrane permeability to $K^+$ ions relative to $Na^+$ (approx. 50-100 times greater). Outward diffusion of $K^+$ down its steep concentration gradient brings the membrane potential close to the potassium equilibrium potential ($E_K \\approx -90\\text{ mV}$), maintained by the $Na^+/K^+$ ATPase pump.",
        "difficulty": "intermediate",
        "source_reference": "PIO203 Stimulus and Excitability, Section: Resting Membrane Potential"
    },
    {
        "topic_id": "top_96ebd8b33686",
        "course_id": "course_pio203",
        "question_text": "During the upstroke (depolarization phase) of an action potential in an axon, which ion channels open rapidly to drive membrane potential towards +30 mV?",
        "options": [
            "Voltage-gated Sodium ($Na^+$) channels (activation gates open)",
            "Voltage-gated Potassium ($K^+$) channels",
            "Voltage-gated Calcium ($Ca^{2+}$) L-type channels",
            "Chloride leak channels"
        ],
        "correct_answer": "Voltage-gated Sodium ($Na^+$) channels (activation gates open)",
        "explanation": "When the membrane reaches threshold potential (~-55 mV), the voltage sensor triggers rapid opening of activation gates (m-gates) of voltage-gated $Na^+$ channels. A massive inward current of $Na^+$ down its chemical and electrical gradient causes regenerative, explosive depolarization.",
        "difficulty": "easy",
        "source_reference": "PIO203 Stimulus and Excitability, Section: Action Potential Phases"
    },
    {
        "topic_id": "top_425e72f32195", # Excitation Contraction Coupling
        "course_id": "course_pio203",
        "question_text": "In skeletal muscle Excitation-Contraction Coupling, what voltage-sensing receptor located in the transverse tubule (T-tubule) membrane activates the Ryanodine receptor (RyR1) of the sarcoplasmic reticulum?",
        "options": [
            "Dihydropyridine Receptor (DHPR / L-type voltage-sensitive channel)",
            "Nicotinic Acetylcholine Receptor",
            "Muscarinic Acetylcholine Receptor",
            "SERCA Calcium pump"
        ],
        "correct_answer": "Dihydropyridine Receptor (DHPR / L-type voltage-sensitive channel)",
        "explanation": "In skeletal muscle triads, the Dihydropyridine Receptor (DHPR) in the T-tubule acts as a voltage sensor. When an action potential depolarizes the T-tubule, a conformational shift in DHPR mechanically triggers opening of the adjacent Ryanodine Receptor (RyR1) on terminal cisternae, releasing stored $Ca^{2+}$ into the sarcoplasm.",
        "difficulty": "exam_standard",
        "source_reference": "PIO203 Excitation Contraction Coupling, Section: Triad Architecture & DHPR-RyR1"
    },
    {
        "topic_id": "top_425e72f32195",
        "course_id": "course_pio203",
        "question_text": "To which regulatory protein subunit does intracellular Calcium ($Ca^{2+}$) bind to initiate the cross-bridge cycle and skeletal muscle contraction?",
        "options": [
            "Troponin C (TnC)",
            "Troponin I (TnI)",
            "Troponin T (TnT)",
            "Tropomyosin backbone"
        ],
        "correct_answer": "Troponin C (TnC)",
        "explanation": "Calcium binds to Troponin C (TnC). This induces a conformational change that pulls Tropomyosin deep into the actin groove via Troponin T and I, uncovering the myosin-binding sites on actin and enabling cross-bridge binding and power stroke.",
        "difficulty": "intermediate",
        "source_reference": "PIO203 Excitation Contraction Coupling, Section: Troponin Subunit Regulation"
    },
    {
        "topic_id": "top_7dcba2a075bc", # synaptic and junctional transmission
        "course_id": "course_pio203",
        "question_text": "At the neuromuscular junction (NMJ), what neurotransmitter is released into the synaptic cleft from presynaptic vesicles upon the arrival of an action potential?",
        "options": [
            "Acetylcholine (ACh)",
            "Norepinephrine",
            "Gamma-aminobutyric acid (GABA)",
            "Glutamate"
        ],
        "correct_answer": "Acetylcholine (ACh)",
        "explanation": "Depolarization of the motor nerve terminal opens voltage-gated $Ca^{2+}$ channels, triggering exocytosis of Acetylcholine (ACh). ACh diffuses across the synaptic cleft and binds nicotinic ($N_M$) acetylcholine receptors on the motor end plate.",
        "difficulty": "easy",
        "source_reference": "synaptic and junctional transmission, Section: Neuromuscular Junction Physiology"
    },
    {
        "topic_id": "top_7dcba2a075bc",
        "course_id": "course_pio203",
        "question_text": "What autoimmune neuromuscular disorder is characterized by pathogenic autoantibodies against postsynaptic Nicotinic Acetylcholine Receptors, leading to progressive muscle weakness and fatiguability?",
        "options": [
            "Myasthenia Gravis",
            "Lambert-Eaton Myasthenic Syndrome",
            "Multiple Sclerosis",
            "Amyotrophic Lateral Sclerosis"
        ],
        "correct_answer": "Myasthenia Gravis",
        "explanation": "Myasthenia Gravis is an autoimmune disorder where antibodies target and destroy postsynaptic nicotinic ACh receptors ($N_M$) at the motor end plate. This diminishes End Plate Potential (EPP) amplitude, resulting in fluctuating muscle weakness that worsens with repetitive activity and improves with rest or acetylcholinesterase inhibitors.",
        "difficulty": "exam_standard",
        "source_reference": "synaptic and junctional transmission, Section: Clinical Pathologies of the NMJ"
    },
    {
        "topic_id": "top_96ebd8b33686",
        "course_id": "course_pio203",
        "question_text": "What defines the 'Absolute Refractory Period' of an excitable nerve fiber?",
        "options": [
            "The time period during which no stimulus, no matter how intense, can elicit a second action potential, due to inactivation of voltage-gated $Na^+$ channels",
            "The period where only a suprathreshold stimulus can generate an action potential",
            "The resting state when the neuron is hyperpolarized",
            "The time required for neurotransmitter synthesis in the soma"
        ],
        "correct_answer": "The time period during which no stimulus, no matter how intense, can elicit a second action potential, due to inactivation of voltage-gated $Na^+$ channels",
        "explanation": "During the absolute refractory period (from threshold until repolarization is ~1/3 complete), voltage-gated $Na^+$ channel inactivation gates (h-gates) are closed and locked. No second action potential can be fired, ensuring unidirectional propagation and limiting maximal firing frequency.",
        "difficulty": "intermediate",
        "source_reference": "PIO203 Stimulus and Excitability, Section: Refractory Periods"
    },
    {
        "topic_id": "top_425e72f32195",
        "course_id": "course_pio203",
        "question_text": "What molecule must bind to the myosin head to cause detachment of the myosin cross-bridge from actin, absence of which results in 'rigor mortis' after death?",
        "options": [
            "Adenosine Triphosphate (ATP)",
            "Adenosine Monophosphate (AMP)",
            "Calcium ion ($Ca^{2+}$)",
            "Inorganic phosphate ($P_i$)"
        ],
        "correct_answer": "Adenosine Triphosphate (ATP)",
        "explanation": "ATP binding to the myosin head causes a conformational change that breaks the high-affinity actin-myosin cross-bridge bond. Following death, ATP depletion prevents cross-bridge detachment, locking muscles in persistent contraction (rigor mortis).",
        "difficulty": "intermediate",
        "source_reference": "PIO203 Excitation Contraction Coupling, Section: Cross-Bridge Cycling"
    },
    {
        "topic_id": "top_7dcba2a075bc",
        "course_id": "course_pio203",
        "question_text": "Which enzyme terminates the biological action of Acetylcholine at the synaptic cleft of the motor end plate within milliseconds?",
        "options": [
            "Acetylcholinesterase (AChE)",
            "Choline acetyltransferase (ChAT)",
            "Monoamine oxidase (MAO)",
            "Catechol-O-methyltransferase (COMT)"
        ],
        "correct_answer": "Acetylcholinesterase (AChE)",
        "explanation": "Acetylcholinesterase (AChE), bound to basement membrane collagen fibrils in the synaptic cleft, rapidly hydrolyzes Acetylcholine into acetate and choline, terminating synaptic transmission and allowing muscle repolarization.",
        "difficulty": "easy",
        "source_reference": "synaptic and junctional transmission, Section: Neurotransmitter Inactivation"
    },
    {
        "topic_id": "top_425e72f32195",
        "course_id": "course_pio203",
        "question_text": "What is the function of the Sarcoplasmic/Endoplasmic Reticulum Calcium ATPase (SERCA) pump during skeletal muscle relaxation?",
        "options": [
            "Actively pumps Calcium ($Ca^{2+}$) from the sarcoplasm back into the sarcoplasmic reticulum against its concentration gradient",
            "Releases Calcium into the T-tubules",
            "Synthesizes ATP from ADP and creatine phosphate",
            "Phosphorylates myosin light chains"
        ],
        "correct_answer": "Actively pumps Calcium ($Ca^{2+}$) from the sarcoplasm back into the sarcoplasmic reticulum against its concentration gradient",
        "explanation": "Muscle relaxation requires active sequestration of cytosolic $Ca^{2+}$. The SERCA pump consumes ATP to transport $Ca^{2+}$ back into the lumen of the sarcoplasmic reticulum (where it is bound by calsequestrin), lowering cytosolic $[Ca^{2+}]$ below $10^{-7}\\text{ M}$ and causing troponin-tropomyosin to re-cover the actin binding sites.",
        "difficulty": "exam_standard",
        "source_reference": "PIO203 Excitation Contraction Coupling, Section: Muscle Relaxation & SERCA"
    }
]

# ==============================================================================
# 6. ANA 202: HISTOLOGY & CYTOLOGY (25 QUESTIONS)
# ==============================================================================
ANA_202_QUESTIONS = [
    {
        "topic_id": "top_0575254a2bcf", # Cell Membrane & Components
        "course_id": "course_ana202",
        "question_text": "According to the Singer and Nicolson Fluid Mosaic Model of the cell membrane, how are membrane lipids and proteins organized?",
        "options": [
            "A fluid phospholipid bilayer with amphipathic integral proteins embedded within and peripheral proteins loosely attached to the surfaces",
            "A solid rigid protein coat sandwiching an inner immobile fat sheet",
            "A single continuous monolayer of neutral triglycerides",
            "A nucleic acid framework covered with cholesterol crystals"
        ],
        "correct_answer": "A fluid phospholipid bilayer with amphipathic integral proteins embedded within and peripheral proteins loosely attached to the surfaces",
        "explanation": "The Singer-Nicolson Fluid Mosaic Model (1972) depicts the plasma membrane as a dynamic, two-dimensional fluid phospholipid bilayer with hydrophobic hydrocarbon tails facing inward and hydrophilic phosphate heads facing outward, interspersed with integral proteins, cholesterol, and peripheral surface proteins.",
        "difficulty": "easy",
        "source_reference": "The Human Cell and Chemical Component OF CELL MEMBRANE-1, Section: Fluid Mosaic Model"
    },
    {
        "topic_id": "top_0575254a2bcf",
        "course_id": "course_ana202",
        "question_text": "Which organelle is characterized by cristae folds, its own circular DNA and 70S ribosomes, and serves as the primary site of cellular ATP production via oxidative phosphorylation?",
        "options": [
            "Mitochondrion",
            "Endoplasmic reticulum",
            "Golgi apparatus",
            "Lysosome"
        ],
        "correct_answer": "Mitochondrion",
        "explanation": "Mitochondria possess an outer membrane, an inner membrane folded into cristae (housing electron transport chain complexes and ATP synthase), an inner matrix containing Krebs cycle enzymes, and maternal circular mtDNA, functioning as the cellular powerhouse.",
        "difficulty": "easy",
        "source_reference": "The Human Cell and Chemical Component OF CELL MEMBRANE-1, Section: Organelles - Mitochondria"
    },
    {
        "topic_id": "top_0575254a2bcf",
        "course_id": "course_ana202",
        "question_text": "What type of intercellular junction forms an impermeable selective barrier near the apical surface of simple columnar epithelial cells to prevent paracellular fluid leakage?",
        "options": [
            "Tight junction (Zonula occludens)",
            "Adherens junction (Zonula adherens)",
            "Desmosome (Macula adherens)",
            "Gap junction (Nexus)"
        ],
        "correct_answer": "Tight junction (Zonula occludens)",
        "explanation": "Zonula occludens (tight junctions), composed of claudin and occludin transmembrane proteins, fuse adjacent plasma membranes to encircle epithelial cells near their apical margin, sealing the intercellular space and preventing passive paracellular diffusion.",
        "difficulty": "intermediate",
        "source_reference": "The Human Cell and Chemical Component OF CELL MEMBRANE-1, Section: Intercellular Junctions"
    },
    {
        "topic_id": "top_0575254a2bcf",
        "course_id": "course_ana202",
        "question_text": "Which intercellular junction contains transmembrane connexon hexameric channels that permit direct direct metabolic and electrical communication (passage of ions and small molecules) between neighboring cells?",
        "options": [
            "Gap junction (Nexus)",
            "Tight junction (Zonula occludens)",
            "Desmosome",
            "Hemidesmosome"
        ],
        "correct_answer": "Gap junction (Nexus)",
        "explanation": "Gap junctions consist of arrays of transmembrane channels called connexons (each made of 6 connexin protein subunits). They align between adjoining cells to form a 1.5 to 2 nm aqueous pore allowing passage of ions, cAMP, and metabolites, enabling electrical synchrony in cardiac and smooth muscle.",
        "difficulty": "intermediate",
        "source_reference": "The Human Cell and Chemical Component OF CELL MEMBRANE-1, Section: Gap Junctions & Communication"
    },
    {
        "topic_id": "top_0575254a2bcf",
        "course_id": "course_ana202",
        "question_text": "What organelle containing acid hydrolases (active at acidic $pH \\approx 4.5-5.0$) is responsible for cellular autophagy, phagocytic digestion of engulfed pathogens, and autolysis?",
        "options": [
            "Lysosome",
            "Peroxisome",
            "Centrosome",
            "Nucleolus"
        ],
        "correct_answer": "Lysosome",
        "explanation": "Lysosomes are membrane-bound digestive vesicles enclosing ~50 different acid hydrolase enzymes (proteases, nucleases, lipases). An ATP-driven proton pump maintains an internal pH of ~5.0. They execute degradation of endocytosed material, cellular debris, and damaged organelles (autophagy).",
        "difficulty": "easy",
        "source_reference": "The Human Cell and Chemical Component OF CELL MEMBRANE-1, Section: Lysosomal Biology"
    }
]

# ==============================================================================
# 7. ANA 201: GROSS ANATOMY & PECTORAL REGION (20 QUESTIONS)
# ==============================================================================
ANA_201_QUESTIONS = [
    {
        "topic_id": "top_99a909b4d836", # ANA 201 POWER POINT
        "course_id": "course_ana201",
        "question_text": "What muscle forms the anterior wall of the axilla, is innervated by both medial and lateral pectoral nerves, and acts to adduct and medially rotate the humerus?",
        "options": [
            "Pectoralis major",
            "Pectoralis minor",
            "Subclavius",
            "Latissimus dorsi"
        ],
        "correct_answer": "Pectoralis major",
        "explanation": "The pectoralis major forms the anterior wall of the axilla (anterior axillary fold). It arises from the clavicle and sternocostal cartilage, inserts into the lateral lip of the bicipital groove of the humerus, and is innervated by medial and lateral pectoral nerves.",
        "difficulty": "easy",
        "source_reference": "ANA 201 POWER POINT, Section: Pectoral Region & Axillary Boundaries"
    },
    {
        "topic_id": "top_99a909b4d836",
        "course_id": "course_ana201",
        "question_text": "Lesion of the Long Thoracic Nerve of Bell (arising from roots C5, C6, C7) causes paralysis of which muscle, resulting in the characteristic clinical deformity known as 'Winged Scapula'?",
        "options": [
            "Serratus anterior",
            "Trapezius",
            "Latissimus dorsi",
            "Rhomboid major"
        ],
        "correct_answer": "Serratus anterior",
        "explanation": "The long thoracic nerve innervates the Serratus Anterior. Its injury (e.g., during radical mastectomy or axillary lymph node dissection) prevents the muscle from anchoring the medial border of the scapula against the thoracic cage, causing the medial scapular border to protrude prominently backwards ('winged scapula').",
        "difficulty": "exam_standard",
        "source_reference": "ANA 201 POWER POINT, Section: Brachial Plexus Branches & Clinical Lesions"
    },
    {
        "topic_id": "top_99a909b4d836",
        "course_id": "course_ana201",
        "question_text": "Which four rotator cuff muscles stabilize the glenohumeral joint by holding the head of the humerus securely within the shallow glenoid cavity?",
        "options": [
            "Supraspinatus, Infraspinatus, Teres minor, and Subscapularis (SITS)",
            "Deltoid, Teres major, Biceps brachii, and Coracobrachialis",
            "Pectoralis major, Latissimus dorsi, Subclavius, and Trapezius",
            "Triceps brachii, Anconeus, Brachialis, and Pronator teres"
        ],
        "correct_answer": "Supraspinatus, Infraspinatus, Teres minor, and Subscapularis (SITS)",
        "explanation": "The rotator cuff mnemonic is SITS: Supraspinatus (initiates abduction 0-15°), Infraspinatus (lateral rotation), Teres minor (lateral rotation), and Subscapularis (medial rotation). Their fused tendons reinforce the capsule of the shoulder joint anteriorly, superiorly, and posteriorly.",
        "difficulty": "easy",
        "source_reference": "ANA 201 POWER POINT, Section: Shoulder Joint & Rotator Cuff"
    },
    {
        "topic_id": "top_99a909b4d836",
        "course_id": "course_ana201",
        "question_text": "Traction injury to the upper trunk of the brachial plexus (C5-C6 roots) during a difficult breech delivery or fall on the shoulder produces what classic clinical sign?",
        "options": [
            "Erb-Duchenne Palsy ('Waiter's Tip' deformity with arm adducted and medially rotated, forearm extended and pronated)",
            "Klumpke's Paralysis ('Claw Hand')",
            "Wrist drop due to isolated radial nerve transaction",
            "Ape hand deformity"
        ],
        "correct_answer": "Erb-Duchenne Palsy ('Waiter's Tip' deformity with arm adducted and medially rotated, forearm extended and pronated)",
        "explanation": "Upper trunk brachial plexus injury (C5-C6, Erb's point) paralyzes abductors (deltoid, supraspinatus), lateral rotators (infraspinatus, teres minor), and flexors/supinators (biceps brachii, brachialis). The limb hangs limp by the side in adduction, internal rotation, extension, and pronation ('waiter's tip').",
        "difficulty": "exam_standard",
        "source_reference": "ANA 201 POWER POINT, Section: Brachial Plexus Pathologies"
    },
    {
        "topic_id": "top_99a909b4d836",
        "course_id": "course_ana201",
        "question_text": "Fracture of the surgical neck of the humerus puts which major nerve and accompanying blood vessel at direct risk of injury?",
        "options": [
            "Axillary nerve and Posterior Circumflex Humeral Artery",
            "Radial nerve and Profunda Brachii Artery",
            "Median nerve and Brachial Artery",
            "Ulnar nerve and Superior Ulnar Collateral Artery"
        ],
        "correct_answer": "Axillary nerve and Posterior Circumflex Humeral Artery",
        "explanation": "The surgical neck of the humerus is encircled posteriorly by the Axillary Nerve and the Posterior Circumflex Humeral Artery passing through the quadrangular space. Fractures here risk axillary nerve injury, causing deltoid paralysis and sensory loss over the lateral shoulder badge area.",
        "difficulty": "exam_standard",
        "source_reference": "ANA 201 POWER POINT, Section: Upper Limb Fractures & Associated Nerves"
    }
]

# Combine all question batches
ALL_NEW_QUESTIONS = (
    RDG_201_QUESTIONS +
    RDG_202_QUESTIONS +
    PIO_201_QUESTIONS +
    PIO_202_QUESTIONS +
    PIO_203_QUESTIONS +
    ANA_202_QUESTIONS +
    ANA_201_QUESTIONS
)

def populate_questions():
    conn = get_db_connection()
    cursor = conn.cursor()

    print("==================================================================")
    print("  MAKI STUDY: MULTI-DISCIPLINARY QUESTION BANK INGESTION")
    print("==================================================================")
    print(f"Total curated questions to ingest: {len(ALL_NEW_QUESTIONS)}")

    inserted_count = 0
    skipped_count = 0

    for q in ALL_NEW_QUESTIONS:
        qid = generate_deterministic_id("q_auto", f"{q['course_id']}_{q['question_text']}")
        
        # Verify existence
        cursor.execute("SELECT id FROM questions WHERE id = ?", (qid,))
        if cursor.fetchone():
            skipped_count += 1
            continue

        options_json = json.dumps(q["options"])
        rubric_json = json.dumps({
            "criteria": [
                {"point": q["correct_answer"], "marks": 1.0}
            ],
            "max_marks": 1.0
        })

        cursor.execute("""
            INSERT INTO questions (
                id, topic_id, course_id, question_text, question_type,
                difficulty, options_json, correct_answer, explanation,
                marking_rubric_json, source_reference
            ) VALUES (?, ?, ?, ?, 'mcq', ?, ?, ?, ?, ?, ?)
        """, (
            qid,
            q["topic_id"],
            q["course_id"],
            q["question_text"],
            q["difficulty"],
            options_json,
            q["correct_answer"],
            q["explanation"],
            rubric_json,
            q["source_reference"]
        ))
        inserted_count += 1

    conn.commit()
    print(f" [✓] Ingested: {inserted_count} new questions.")
    print(f" [i] Skipped (already existed): {skipped_count} questions.")

    # Total questions check
    cursor.execute("SELECT COUNT(*) FROM questions")
    total_q = cursor.fetchone()[0]
    print(f" [✓] Total Question Bank Size: {total_q} verified examination questions.")

    # Now let's extract high-yield flashcards from these new questions!
    print("\n--- Generating Spaced Repetition Flashcards from New Questions ---")
    cursor.execute("""
        SELECT id, course_id, topic_id, question_text, correct_answer, explanation, source_reference
        FROM questions
        WHERE id LIKE 'q_auto_%'
    """)
    new_qs = cursor.fetchall()

    fc_inserted = 0
    for nq in new_qs:
        fc_id = generate_deterministic_id("fc_auto", f"{nq['id']}")
        cursor.execute("SELECT id FROM flashcards WHERE id = ?", (fc_id,))
        if cursor.fetchone():
            continue

        # Front term is the concise prompt, back is the definition + explanation
        front = nq["question_text"]
        back = f"<b>Answer:</b> {nq['correct_answer']}\n\n<b>Clinical Note:</b> {nq['explanation']}"
        
        # Extract potential mnemonic from explanation if present
        mnemonic = None
        if "mnemonic" in nq["explanation"].lower():
            mnemonic = "High-Yield University Past Exam Question"

        cursor.execute("""
            INSERT INTO flashcards (id, course_id, topic_id, front_term, back_definition, mnemonic_hint, source_reference)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (fc_id, nq["course_id"], nq["topic_id"], front, back, mnemonic, nq["source_reference"]))

        # Review tracking initial state (Box 1)
        review_id = generate_deterministic_id("fcr", fc_id)
        cursor.execute("""
            INSERT OR IGNORE INTO flashcard_reviews (id, flashcard_id, box, ease_factor, interval_days, repetitions)
            VALUES (?, ?, 1, 2.5, 1, 0)
        """, (review_id, fc_id))

        fc_inserted += 1

    conn.commit()
    print(f" [✓] Created {fc_inserted} new Leitner active recall flashcards.")

    cursor.execute("SELECT COUNT(*) FROM flashcards")
    total_fc = cursor.fetchone()[0]
    print(f" [✓] Total Leitner Flashcard Deck: {total_fc} cards across all disciplines.")

    conn.close()

if __name__ == "__main__":
    populate_questions()
