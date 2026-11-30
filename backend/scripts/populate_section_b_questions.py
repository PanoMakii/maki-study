"""
populate_section_b_questions.py
Populates 20 high-yield Section B (Paper II / Written Theory) examination questions
with structured sub-questions and university-standard marking schemes / rubrics.
"""
import sqlite3
import json
import uuid
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "db" / "maki_study.db"

QUESTIONS = [
    # ----------------------------------------------------
    # RDG 201: Radiation Protection & Patient Care
    # ----------------------------------------------------
    {
        "id": "q_secb_rdg201_01",
        "topic_id": "top_70ae79f6df53",
        "course_id": "course_rdg201",
        "question_text": "(a) Define the ALARA principle in medical radiography. [3 marks]\n(b) Detail the three cardinal principles of radiation protection (Time, Distance, Shielding) and their practical clinical implementation. [9 marks]\n(c) State the Inverse Square Law, write its mathematical formula, and calculate the radiation intensity at 4 meters if the exposure rate is 100 mR/hr at 1 meter. [8 marks]",
        "question_type": "written",
        "difficulty": "exam_standard",
        "options_json": "[]",
        "correct_answer": "(a) ALARA stands for 'As Low As Reasonably Achievable'. It is an ethical and regulatory principle that mandates all radiation exposures must be kept as low as possible, taking into account economic and societal factors.\n\n(b) Three Cardinal Principles:\n1. Time: Minimizing the duration of radiation exposure directly reduces dose. In fluoroscopy, use pulsed beam and keep foot off exposure pedal when not actively viewing.\n2. Distance: Maximizing distance from the radiation source is the most effective protection mechanism due to the inverse square law. Radiographers should step back at least 2 meters (6 feet) during mobile radiography.\n3. Shielding: Placing attenuating material (lead aprons >=0.5mm Pb equivalent, thyroid shields, gonad shields, mobile lead screens) between the radiation source and the individual.\n\n(c) Inverse Square Law: The intensity of radiation is inversely proportional to the square of the distance from the source.\nFormula: I1 / I2 = (d2)^2 / (d1)^2, or I2 = I1 * (d1/d2)^2.\nCalculation: I1 = 100 mR/hr, d1 = 1 m, d2 = 4 m.\nI2 = 100 * (1 / 4)^2 = 100 * (1 / 16) = 6.25 mR/hr.\nAt 4 meters, the radiation intensity drops dramatically to 6.25 mR/hr.",
        "marking_rubric_json": json.dumps({
            "total_marks": 20,
            "key_points": [
                "ALARA definition: As Low As Reasonably Achievable [3 marks]",
                "Cardinal Principle 1 - Time: direct proportionality, minimizing beam-on time [3 marks]",
                "Cardinal Principle 2 - Distance: exponential dose reduction, 2m mobile rule [3 marks]",
                "Cardinal Principle 3 - Shielding: lead equivalents (0.25-0.5mm Pb), personal PPE [3 marks]",
                "Inverse Square Law statement and formula I1/I2 = (d2/d1)^2 [4 marks]",
                "Correct calculation showing working: 100 / 16 = 6.25 mR/hr [4 marks]"
            ]
        }),
        "explanation": "Examiner Focus: Inverse square law calculations frequently appear in Nigerian university Radiography professional exams. Always show the formula, substituted values, and units (mR/hr or mGy/hr)."
    },
    {
        "id": "q_secb_rdg201_02",
        "topic_id": "top_018be7ce2444",
        "course_id": "course_rdg201",
        "question_text": "(a) Outline the core biomechanical principles of safe patient transfer from a wheelchair to an examination table. [6 marks]\n(b) Describe step-by-step the assisted standing pivot transfer technique. [8 marks]\n(c) Enumerate four critical precautions when handling a patient with an indwelling urinary catheter and an IV infusion line. [6 marks]",
        "question_type": "written",
        "difficulty": "exam_standard",
        "options_json": "[]",
        "correct_answer": "(a) Biomechanical Principles:\n1. Maintain a wide base of support (feet shoulder-width apart).\n2. Keep the center of gravity low by bending at knees and hips, never at the waist.\n3. Keep the patient's weight close to your body to minimize lumbar torque.\n4. Avoid twisting the torso; pivot with your feet.\n5. Use major leg muscles (quadriceps and gluteals) rather than back muscles.\n\n(b) Assisted Standing Pivot Transfer:\n1. Position the wheelchair at a 45-degree angle to the table with the patient's stronger side closest to the table.\n2. Lock both wheelchair brakes and fold away or remove footrests.\n3. Inform the patient of the procedure and have them slide forward to the edge of the seat.\n4. Place your knees and feet on either side of the patient's weak knee for stability.\n5. Place your hands under the patient's axillae or grasp a transfer belt.\n6. Count '1, 2, 3' and lift smoothly to a standing position.\n7. Pivot the patient on their stronger foot until their back is to the table.\n8. Lower the patient gently onto the tabletop.\n\n(c) Precautions:\n1. Keep the urinary drainage bag below the level of the bladder at all times to prevent retrograde flow and urinary tract infection (UTI).\n2. Never clamp or kink the catheter drainage tubing unless instructed for a specific procedure.\n3. Keep IV infusion bag 18 to 24 inches above the infusion site to maintain hydrostatic pressure and avoid retrograde venous blood backflow.\n4. Prevent tension, pulling, or dislodgement of cannula when turning or moving the patient.",
        "marking_rubric_json": json.dumps({
            "total_marks": 20,
            "key_points": [
                "Biomechanical rules: wide base, bend knees not back, hold load close, pivot feet [6 marks]",
                "Wheelchair positioning at 45 degrees, locking brakes, footrests cleared [2 marks]",
                "Patient explanation, forward slide, knee blocking for stability [3 marks]",
                "Smooth pivot on stronger foot and seated descent [3 marks]",
                "Urinary bag strictly below bladder level to prevent retrograde reflux/UTI [3 marks]",
                "IV bag 18-24 inches above site to maintain drip flow; zero line tension [3 marks]"
            ]
        }),
        "explanation": "Patient Care Alert: Keeping the urine bag above the bladder is an automatic failure point in clinical OSPE/spotter exams because of severe hospital-acquired infection risks."
    },
    {
        "id": "q_secb_rdg201_03",
        "topic_id": "top_5d10a8b02943",
        "course_id": "course_rdg201",
        "question_text": "(a) Contrast stochastic and deterministic (tissue reactions) effects of ionizing radiation with respect to threshold dose, probability, severity, and two clinical examples of each. [10 marks]\n(b) Discuss the design and specifications of primary and secondary radiation barriers in a diagnostic X-ray room. [10 marks]",
        "question_type": "written",
        "difficulty": "exam_standard",
        "options_json": "[]",
        "correct_answer": "(a) Contrast between Radiation Effects:\n1. Deterministic Effects (Tissue Reactions):\n- Threshold dose: Yes, exist above a specific threshold dose.\n- Probability: 100% once threshold is exceeded.\n- Severity: Dose-dependent; increases with higher dose.\n- Mechanism: Direct cell killing / tissue damage.\n- Examples: Radiation-induced skin erythema, cataracts (lens of eye), epilation, acute radiation sickness.\n\n2. Stochastic Effects (Probabilistic):\n- Threshold dose: Non-threshold (linear non-threshold, LNT model).\n- Probability: Proportional to dose (higher dose = higher chance).\n- Severity: Independent of dose (all-or-none phenomenon).\n- Mechanism: DNA mutation / sublethal cell transformation.\n- Examples: Radiation-induced carcinogenesis (leukemia, thyroid cancer) and hereditary/genetic mutations.\n\n(b) Primary and Secondary Radiation Barriers:\n1. Primary Barriers:\n- Intercept the useful/primary direct X-ray beam.\n- Located on walls where the X-ray tube can be directed (e.g. behind chest bucky).\n- Standard thickness: 1/16 inch (1.6 mm) lead equivalent.\n- Height requirement: Must extend at least 7 feet (2.1 meters) up from the floor.\n\n2. Secondary Barriers:\n- Intercept leakage radiation from the tube housing and scatter radiation from the patient.\n- Located on all walls and ceilings not hit by the primary beam, control booths, and observation windows.\n- Standard thickness: 1/32 inch (0.8 mm) lead equivalent.\n- Control booth must be designed so scatter must bounce at least twice before reaching the radiographer; observation window contains lead acrylic/glass with 1.5mm Pb equivalent.",
        "marking_rubric_json": json.dumps({
            "total_marks": 20,
            "key_points": [
                "Deterministic: threshold present, severity proportional to dose, examples (erythema, cataract) [5 marks]",
                "Stochastic: no threshold (LNT), probability proportional to dose, severity constant, examples (cancer, genetic) [5 marks]",
                "Primary barriers: intercept direct beam, 1.6mm (1/16 in) Pb, 2.1m (7 ft) high [5 marks]",
                "Secondary barriers: intercept scatter/leakage, 0.8mm (1/32 in) Pb, control booth double-bounce rule [5 marks]"
            ]
        }),
        "explanation": "High Yield Rule: Primary barrier = 1.6 mm Pb, 7 feet height. Secondary barrier = 0.8 mm Pb."
    },

    # ----------------------------------------------------
    # RDG 202: Radiographic Techniques & Clinic Practice
    # ----------------------------------------------------
    {
        "id": "q_secb_rdg202_01",
        "topic_id": "top_ab80090b1d75",
        "course_id": "course_rdg202",
        "question_text": "(a) Compare Posteroanterior (PA) and Anteroposterior (AP) chest projections regarding cardiac magnification, scapular superimposition, clavicle appearance, and diaphragm position. [8 marks]\n(b) State the five essential radiographic criteria that define an optimal erect PA chest radiograph. [7 marks]\n(c) Explain the rationale behind using a 180 cm (72 inches) Source-to-Image Distance (SID) in chest radiography. [5 marks]",
        "question_type": "written",
        "difficulty": "exam_standard",
        "options_json": "[]",
        "correct_answer": "(a) PA vs AP Chest Projections Comparison:\n1. Heart Magnification: In PA, the heart is anterior and closer to the detector (minimal OID), resulting in true anatomical size. In AP, increased OID causes artificial cardiomegaly (false cardiac enlargement).\n2. Scapulae: In PA, shoulders are rolled forward, rotating scapulae lateral to the lung fields. In AP, scapulae remain superimposed over the upper peripheral lung fields.\n3. Clavicles: In PA, clavicles project more horizontally and lower over the 3rd/4th rib spaces. In AP, clavicles project higher and more vertically over the lung apices.\n4. Diaphragm: In PA (erect), abdominal viscera descend allowing maximum lung expansion (10 posterior ribs). In AP (frequently recumbent/semi-erect), diaphragm is elevated, reducing visible lung volume.\n\n(b) Five Radiographic Criteria of Optimal PA Chest:\n1. Full lung fields visible from apices above clavicles to bilateral costophrenic and cardiophrenic angles.\n2. Good inspiration showing at least 10 posterior ribs (or 6 anterior ribs) above diaphragm level.\n3. No patient rotation: symmetric distance from medial ends of clavicles to the thoracic spinous processes.\n4. Scapulae rotated outside the lateral lung fields.\n5. Penetration and contrast: faint visualization of thoracic vertebrae and vascular markings through the cardiac shadow.\n\n(c) 180 cm (72 inches) SID Rationale:\n1. Reduces divergence of X-ray beam, thereby minimizing geometric magnification of anterior thoracic structures (heart and great vessels).\n2. Increases spatial resolution (recorded detail) by decreasing penumbra (geometric unsharpness).",
        "marking_rubric_json": json.dumps({
            "total_marks": 20,
            "key_points": [
                "Cardiac magnification comparison: minimal OID in PA vs magnified in AP [2 marks]",
                "Scapulae: rotated clear of lung fields in PA vs superimposed in AP [2 marks]",
                "Clavicles: horizontal below apices in PA vs vertical/higher in AP [2 marks]",
                "Diaphragm/inspiration differences erect vs recumbent [2 marks]",
                "5 criteria: full apices-to-angles, 10 posterior ribs, no rotation (clavicle-spinous equality), scapulae clear, adequate penetration [7 marks]",
                "180 cm SID: minimizes magnification of heart and decreases penumbra / increases sharpness [5 marks]"
            ]
        }),
        "explanation": "Examiner favorite: The 10-posterior-ribs rule and the equidistant clavicle-to-spinous-process measurement confirm proper inspiration and zero rotation."
    },
    {
        "id": "q_secb_rdg202_02",
        "topic_id": "top_ab80090b1d75",
        "course_id": "course_rdg202",
        "question_text": "(a) Describe patient positioning, central ray centering, and breathing instructions for an AP Pelvis radiograph. [8 marks]\n(b) Explain why the lower limbs must be rotated 15 to 20 degrees internally in a non-trauma AP pelvis, and describe the radiological appearance of the femoral necks if correctly positioned. [7 marks]\n(c) What severe clinical condition contraindicates this internal rotation, and how should the examination proceed? [5 marks]",
        "question_type": "written",
        "difficulty": "exam_standard",
        "options_json": "[]",
        "correct_answer": "(a) AP Pelvis Radiograph Procedure:\n1. Patient Positioning: Patient supine on radiographic table with mid-sagittal plane aligned to table centerline. Ensure ASIS are equidistant from tabletop to prevent pelvis rotation.\n2. Lower Limbs: Rotate entire lower extremities internally 15 to 20 degrees (toes touching) in non-trauma.\n3. Central Ray: Directed perpendicular to image receptor, centered midway between ASIS and superior border of pubic symphysis (approximately 5 cm / 2 inches inferior to ASIS level).\n4. Respiration: Suspended respiration on full expiration (ensures abdominal organs are elevated and motionless).\n\n(b) Internal Rotation Rationale:\n- The femoral neck normally has an anteversion angle of 15 to 20 degrees.\n- Internal rotation aligns the femoral necks parallel to the image receptor plane.\n- Radiographic Appearance: Femoral necks are demonstrated in true profile without foreshortening, and the greater trochanters are seen in profile laterally while lesser trochanters are barely visible or superimposed behind the femoral shaft.\n\n(c) Contraindication:\n- Suspected hip fracture or acute pelvis/femoral trauma. Attempting internal rotation can displace bone fragments, sever the femoral or obturator blood supply, and cause avascular necrosis of the femoral head.\n- Clinical Action: Radiograph the pelvis and hip strictly 'as is' (without rotating the leg) and proceed with a cross-table lateral hip projection (Danelius-Miller method) if hip evaluation is required.",
        "marking_rubric_json": json.dumps({
            "total_marks": 20,
            "key_points": [
                "Supine position, equal ASIS alignment to prevent rotation [3 marks]",
                "Central ray 5 cm (2 in) inferior to ASIS / midpoint to symphysis [3 marks]",
                "Suspended expiration breathing instruction [2 marks]",
                "15-20 deg internal rotation offsets natural femoral anteversion [3 marks]",
                "Visual appearance: femoral necks in true profile, lesser trochanters concealed [4 marks]",
                "Contraindication: suspected fracture/trauma; causes fragment displacement/AVN [3 marks]",
                "Trauma protocol: examine 'as is' + cross-table lateral (Danelius-Miller) [2 marks]"
            ]
        }),
        "explanation": "Safety Alert: Never internally rotate the leg of a patient presenting with an externally rotated, shortened lower extremity (hallmark of fractured neck of femur)."
    },

    # ----------------------------------------------------
    # ANA 201: Gross Anatomy (Upper Limb & General)
    # ----------------------------------------------------
    {
        "id": "q_secb_ana201_01",
        "topic_id": "top_99a909b4d836",
        "course_id": "course_ana201",
        "question_text": "(a) Describe the organization of the Brachial Plexus under the headings of Roots, Trunks, Divisions, Cords, and Terminal Branches. [10 marks]\n(b) Differentiate between Erb-Duchenne Palsy (Upper Brachial Plexus injury) and Klumpke Palsy (Lower Brachial Plexus injury) regarding spinal roots involved, etiology, motor deficits, and classic clinical deformity. [10 marks]",
        "question_type": "written",
        "difficulty": "exam_standard",
        "options_json": "[]",
        "correct_answer": "(a) Brachial Plexus Organization (Mnemonic: Remember To Drink Cold Beer):\n1. Roots: Formed by ventral rami of spinal nerves C5, C6, C7, C8, and T1. Located in the neck between anterior and middle scalene muscles.\n2. Trunks: 3 trunks located in the posterior triangle of the neck:\n- Upper Trunk: C5 + C6.\n- Middle Trunk: C7.\n- Lower Trunk: C8 + T1.\n3. Divisions: Behind the clavicle, each trunk splits into an Anterior and Posterior division (6 divisions total: 3 anterior for flexors, 3 posterior for extensors).\n4. Cords: Located in the axilla, named by their relationship to the axillary artery:\n- Lateral Cord: Anterior divisions of upper and middle trunks (C5, C6, C7).\n- Medial Cord: Anterior division of lower trunk (C8, T1).\n- Posterior Cord: Posterior divisions of all three trunks (C5 to T1).\n5. Terminal Branches:\n- Musculocutaneous nerve (Lateral cord)\n- Axillary nerve (Posterior cord)\n- Radial nerve (Posterior cord)\n- Median nerve (Formed by lateral and medial cord roots)\n- Ulnar nerve (Medial cord)\n\n(b) Erb-Duchenne vs Klumpke Palsy:\n1. Erb-Duchenne Palsy:\n- Roots: Upper trunk (C5, C6) at Erb's point.\n- Etiology: Excessive increase in angle between neck and shoulder (e.g., difficult vertex delivery with shoulder dystocia, fall onto shoulder).\n- Muscles paralyzed: Deltoid, biceps brachii, brachialis, supraspinatus, infraspinatus, supinator.\n- Clinical deformity: 'Waiter's tip' (Policeman's tip) posture: arm adducted, medially rotated, elbow extended, forearm pronated.\n\n2. Klumpke Palsy:\n- Roots: Lower trunk (C8, T1).\n- Etiology: Sudden upward traction on the abducted arm (e.g., breech delivery pulling arm overhead, falling from a tree and catching a branch).\n- Muscles paralyzed: Intrinsic muscles of hand (lumbricals, interossei, thenar/hypothenar).\n- Clinical deformity: 'Claw hand' (hyperextension at MCP joints and flexion at PIP/DIP joints); Horner syndrome if T1 sympathetic root is avulsed.",
        "marking_rubric_json": json.dumps({
            "total_marks": 20,
            "key_points": [
                "Roots C5-T1 and scalene triangle location [2 marks]",
                "Upper (C5-6), Middle (C7), Lower (C8-T1) trunks [2 marks]",
                "6 divisions (anterior flexor, posterior extensor) behind clavicle [2 marks]",
                "Lateral, medial, posterior cords relative to axillary artery [2 marks]",
                "5 terminal branches: musculocutaneous, axillary, radial, median, ulnar [2 marks]",
                "Erb's: C5-C6 roots, shoulder-neck traction, waiter's tip deformity [5 marks]",
                "Klumpke: C8-T1 roots, upward pull/breech, claw hand deformity, Horner syndrome [5 marks]"
            ]
        }),
        "explanation": "Remember Mnemonic: C5-C6 waiter's tip; C8-T1 claw hand. High-yield distinction tested in both written and MCQ papers."
    },
    {
        "id": "q_secb_ana201_02",
        "topic_id": "top_1f516b076a2f",
        "course_id": "course_ana201",
        "question_text": "(a) Define the Cubital Fossa and state its superior, medial, lateral boundaries, floor, and roof. [8 marks]\n(b) List the contents of the Cubital Fossa from medial to lateral. [6 marks]\n(c) Describe the anatomy of the Median Cubital Vein in the fossa's roof and explain why it is the preferred clinical site for venipuncture and intravenous catheterization. [6 marks]",
        "question_type": "written",
        "difficulty": "exam_standard",
        "options_json": "[]",
        "correct_answer": "(a) Cubital Fossa Boundaries:\n- Definition: A triangular depression located on the anterior aspect of the elbow.\n- Superior Boundary: An imaginary horizontal line connecting the medial and lateral epicondyles of the humerus.\n- Medial Boundary: Lateral border of Pronator Teres.\n- Lateral Boundary: Medial border of Brachioradialis.\n- Apex: Point where Brachioradialis crosses Pronator Teres.\n- Floor: Brachialis muscle proximally and Supinator muscle distally.\n- Roof: Skin, superficial fascia, median cubital vein, medial and lateral antebrachial cutaneous nerves, bicipital aponeurosis, and deep fascia.\n\n(b) Contents of Cubital Fossa (from Medial to Lateral - Mnemonic: MBBR / My Brother Bleeds Red):\n1. Median Nerve\n2. Brachial Artery (and its bifurcation into radial and ulnar arteries)\n3. Biceps Brachii Tendon\n4. Radial Nerve (deep between brachioradialis and brachialis)\n\n(c) Median Cubital Vein & Clinical Venipuncture:\n- Anatomy: Runs obliquely across the roof of the cubital fossa from the cephalic vein laterally to the basilic vein medially.\n- Preferred Site Rationale:\n1. Large caliber and superficial location makes it readily visible and easily palpable.\n2. Relatively stationary: It is anchored by a perforating branch that connects it to deep veins, preventing it from 'rolling' during needle puncture.\n3. Safety: It lies superficial to the tough fibrous Bicipital Aponeurosis, which separates and protects the underlying brachial artery and median nerve from accidental needle puncture.",
        "marking_rubric_json": json.dumps({
            "total_marks": 20,
            "key_points": [
                "Boundaries: intercondylar line (sup), pronator teres (med), brachioradialis (lat) [3 marks]",
                "Floor: brachialis and supinator muscles [2 marks]",
                "Roof: skin, fascia, median cubital vein, bicipital aponeurosis [3 marks]",
                "Contents medial to lateral: Median nerve, Brachial artery, Biceps tendon, Radial nerve [6 marks]",
                "Median cubital vein: connects cephalic and basilic veins [2 marks]",
                "Venipuncture reasons: large/prominent, anchored by perforator (no rolling), protected from artery by bicipital aponeurosis [4 marks]"
            ]
        }),
        "explanation": "Key Clinical Pearl: The bicipital aponeurosis is the 'lifesaver' structure that prevents a phlebotomist or radiographer from puncturing the brachial artery during venipuncture."
    },

    # ----------------------------------------------------
    # PIO 201: Blood & Hematology Physiology
    # ----------------------------------------------------
    {
        "id": "q_secb_pio201_01",
        "topic_id": "top_dcee06f62157",
        "course_id": "course_pio201",
        "question_text": "(a) Enumerate the sequential stages of Erythropoiesis from pluripotent stem cell to mature erythrocyte. [6 marks]\n(b) Describe the feedback regulation of erythropoietin (EPO) secretion in response to renal hypoxia. [8 marks]\n(c) Discuss the specific biochemical roles of Vitamin B12, Folic Acid, and Iron in red blood cell development and state the consequences of their deficiency. [6 marks]",
        "question_type": "written",
        "difficulty": "exam_standard",
        "options_json": "[]",
        "correct_answer": "(a) Sequential Stages of Erythropoiesis:\n1. Pluripotent Hemopoietic Stem Cell (PHSC / HSC)\n2. Common Myeloid Progenitor (CFU-GEMM)\n3. Burst-Forming Unit-Erythroid (BFU-E) -> Colony-Forming Unit-Erythroid (CFU-E)\n4. Proerythroblast (first morphologically recognizable stage, large nucleus)\n5. Basophilic Erythroblast (early normoblast; RNA accumulation)\n6. Polychromatophilic Erythroblast (intermediate normoblast; hemoglobin synthesis starts)\n7. Orthochromatophilic Erythroblast (late normoblast; maximum hemoglobin, nucleus extruded)\n8. Reticulocyte (enters circulation; residual ribosomal RNA mesh)\n9. Mature Erythrocyte (biconcave, non-nucleated disc, lifespan 120 days)\n\n(b) Feedback Regulation of Erythropoietin (EPO):\n1. Stimulus: Tissue hypoxia (decreased arterial PO2, anemia, high altitude, lung disease, reduced renal blood flow).\n2. Sensor: Peritubular interstitial cells in the renal cortex detect hypoxia via hypoxia-inducible factor 1-alpha (HIF-1alpha).\n3. Secretion: Under normal oxygen, HIF-1alpha is hydroxylated and degraded. Under hypoxia, HIF-1alpha is stabilized and upregulates the EPO gene. Kidney produces ~85-90% of EPO (liver produces remaining 10-15%).\n4. Target: EPO enters circulation and binds to EPO receptors on CFU-E and proerythroblasts in bone marrow.\n5. Effect: Inhibits apoptosis, promotes differentiation and proliferation of erythroid precursors, and accelerates reticulocyte release.\n6. Negative Feedback: Increased RBC mass elevates oxygen-carrying capacity and delivers more O2 to renal cells, turning off EPO hypersecretion.\n\n(c) Nutritional Roles and Deficiencies:\n1. Iron ($Fe^{2+}$): Essential for heme synthesis. Deficiency causes Microcytic Hypochromic Anemia (low MCV, low MCH).\n2. Vitamin B12 (Cobalamin): Required for synthesis of thymidine triphosphate (dTTP) and DNA replication. Deficiency leads to Megaloblastic Anemia and subacute combined degeneration of the spinal cord (neuropathy).\n3. Folic Acid: Essential for purine and pyrimidine synthesis. Deficiency also causes Megaloblastic Anemia (large, immature macrocytes) and fetal neural tube defects, but without neurological deficits.",
        "marking_rubric_json": json.dumps({
            "total_marks": 20,
            "key_points": [
                "Erythropoiesis stages: proerythroblast -> basophilic -> polychromatophilic -> orthochromatic (nucleus extruded) -> reticulocyte -> mature RBC [6 marks]",
                "Hypoxia trigger: low PO2, anemia, high altitude [2 marks]",
                "Renal peritubular cells, HIF-1alpha stabilization [3 marks]",
                "EPO action on bone marrow CFU-E: anti-apoptosis, proliferation [3 marks]",
                "Iron role in heme and microcytic hypochromic anemia [2 marks]",
                "B12 & Folate roles in DNA/thymidine synthesis and megaloblastic anemia [4 marks]"
            ]
        }),
        "explanation": "Remember: Extrusion of the nucleus occurs at the late normoblast (orthochromatophilic) stage. Reticulocytes mature into erythrocytes within 24-48 hours in peripheral blood."
    },
    {
        "id": "q_secb_pio201_02",
        "topic_id": "top_5d27905bd6d2",
        "course_id": "course_pio201",
        "question_text": "(a) Explain the pathophysiology of Hemolytic Disease of the Newborn (Erythroblastosis Fetalis) with respect to maternal and fetal Rh status across first and second pregnancies. [10 marks]\n(b) Detail the clinical manifestations in the affected infant, explaining why kernicterus is a grave risk. [5 marks]\n(c) Describe the mechanism and protocol of Rho(D) immune globulin (RhoGAM) prophylaxis. [5 marks]",
        "question_type": "written",
        "difficulty": "exam_standard",
        "options_json": "[]",
        "correct_answer": "(a) Pathophysiology of Rh Incompatibility:\n1. Prerequisites: Rh-negative mother (dd) carrying an Rh-positive fetus (Dd, inherited from Rh-positive father).\n2. First Pregnancy / Sensitization:\n- Fetal and maternal circulations are separated by the placental barrier during pregnancy.\n- During labor, delivery, or feto-maternal hemorrhage (placental abruption, amniocentesis), fetal Rh-positive red cells enter the maternal bloodstream.\n- The mother's immune system recognizes the foreign Rh(D) antigen and produces anti-Rh antibodies.\n- Primary immune response produces IgM antibodies (which cannot cross placenta), and later IgG antibodies. The first baby is usually unaffected and born healthy.\n3. Subsequent Pregnancies:\n- In a subsequent Rh-positive pregnancy, even trace fetal Rh antigens trigger a secondary (anamnestic) maternal immune response.\n- High titers of maternal anti-Rh IgG antibodies cross the placenta via Fc receptors into the fetal circulation.\n- Maternal IgG binds to fetal Rh-positive erythrocytes, causing extravascular hemolysis by fetal splenic macrophages.\n\n(b) Clinical Manifestations & Kernicterus:\n1. Severe fetal anemia and compensatory hepatosplenomegaly.\n2. Hydrops Fetalis: Massive generalized edema, ascites, and high-output heart failure due to severe hypoalbuminemia and anemia.\n3. Erythroblastosis: Immature nucleated erythroblasts released into fetal peripheral blood.\n4. Kernicterus (Bilirubin Encephalopathy):\n- Accelerated hemolysis releases massive unconjugated (indirect) lipid-soluble bilirubin.\n- In utero, the placenta clears bilirubin; after birth, the neonatal liver is immature (low UDP-glucuronosyltransferase activity).\n- Unconjugated bilirubin crosses the immature blood-brain barrier and deposits in the basal ganglia, causing permanent neurological damage, choreoathetosis, cerebral palsy, sensorineural hearing loss, or death.\n\n(c) RhoGAM Prophylaxis:\n- Agent: Rho(D) immune globulin contains concentrated passive anti-Rh(D) antibodies.\n- Administration: Given intramuscularly to an Rh-negative unsensitized mother at 28 weeks gestation and within 72 hours following delivery of an Rh-positive infant (or after abortion/miscarriage).\n- Mechanism: The administered antibodies bind and destroy fetal Rh-positive red cells in maternal circulation before maternal B-lymphocytes can recognize them and develop active immunity.",
        "marking_rubric_json": json.dumps({
            "total_marks": 20,
            "key_points": [
                "Rh- mother and Rh+ fetus requirement [2 marks]",
                "First pregnancy delivery fetomaternal hemorrhage -> maternal sensitization [4 marks]",
                "Second pregnancy: maternal IgG anti-D crosses placenta causing fetal hemolysis [4 marks]",
                "Clinical signs: hydrops fetalis, severe anemia, hepatosplenomegaly [2 marks]",
                "Kernicterus: lipid-soluble unconjugated bilirubin crosses BBB to basal ganglia [3 marks]",
                "RhoGAM: passive anti-D given at 28 weeks and within 72 hrs of delivery [3 marks]",
                "RhoGAM mechanism: neutralizes fetal RBCs before maternal immune activation [2 marks]"
            ]
        }),
        "explanation": "Critical distinction: IgM vs IgG antibodies. ABO incompatibility is less severe than Rh because anti-A/B are naturally occurring IgM, whereas anti-D is acquired IgG."
    },

    # ----------------------------------------------------
    # PIO 202: Gastrointestinal Physiology
    # ----------------------------------------------------
    {
        "id": "q_secb_pio202_01",
        "topic_id": "top_ed10498a7109",
        "course_id": "course_pio202",
        "question_text": "(a) Describe the three phases of gastric acid secretion (Cephalic, Gastric, Intestinal), outlining the stimuli, pathways, and percentage contribution of each phase. [9 marks]\n(b) Detail the cellular mechanism of hydrochloric acid (HCl) synthesis by parietal (oxyntic) cells, highlighting the H+/K+ ATPase pump and bicarbonate-chloride exchanger ('alkaline tide'). [8 marks]\n(c) Explain the pharmacological mechanism of action of Omeprazole and Ranitidine in suppressing gastric acidity. [3 marks]",
        "question_type": "written",
        "difficulty": "exam_standard",
        "options_json": "[]",
        "correct_answer": "(a) Three Phases of Gastric Acid Secretion:\n1. Cephalic Phase (~30% of total secretion):\n- Stimuli: Sight, smell, thought, or taste of food.\n- Pathway: Vagus nerve (CN X) stimulation releases acetylcholine (ACh) onto parietal cells, G-cells (releasing gastrin via GRP), and ECL cells (releasing histamine). Conditioned reflex mediated by the cerebral cortex and hypothalamus.\n2. Gastric Phase (~60% of total secretion):\n- Stimuli: Distension of the stomach (mechanoreceptors) and presence of peptides/amino acids (chemoreceptors).\n- Pathway: Local myenteric reflexes and long vagovagal reflexes cause strong release of gastrin from antral G cells. Gastrin stimulates ECL cells to release histamine, which triggers maximal HCl secretion.\n3. Intestinal Phase (~10% of total secretion):\n- Stimuli: Entry of chyme into the duodenum.\n- Pathway: Initially, duodenal G cells release gastrin. As chyme acidifies (pH < 3), enterogastrones (secretin, CCK, GIP, somatostatin) are released, which inhibit gastric acid secretion and motility.\n\n(b) Cellular Mechanism of HCl Synthesis:\n1. Inside the parietal cell, CO2 and H2O are combined by Carbonic Anhydrase (CA) to form H2CO3, which dissociates into H+ and HCO3-.\n2. H+/K+ ATPase Proton Pump: Located on the apical (luminal) membrane. Actively pumps H+ out into the gastric lumen against a 1-million-to-1 concentration gradient while pumping K+ into the cell.\n3. Cl- Transport: Cl- enters the parietal cell at the basolateral membrane via an anion antiporter in exchange for HCO3-, and then exits into the lumen through apical Cl- channels.\n4. In the gastric lumen, H+ and Cl- combine to produce Hydrochloric Acid (pH 0.8 - 1.5).\n5. Alkaline Tide: The export of HCO3- across the basolateral membrane into gastric venous blood raises systemic blood pH transiently after a meal.\n\n(c) Pharmacological Mechanisms:\n1. Omeprazole (Proton Pump Inhibitor / PPI): Irreversibly binds and inhibits the H+/K+ ATPase enzyme on the apical membrane of parietal cells, blocking the final common pathway of acid secretion.\n2. Ranitidine / Cimetidine (H2 Receptor Antagonist): Competitively blocks H2 histamine receptors on the basolateral membrane of parietal cells, preventing histamine-induced cAMP elevation.",
        "marking_rubric_json": json.dumps({
            "total_marks": 20,
            "key_points": [
                "Cephalic phase: 30%, sensory/vagus/ACh/conditioned reflex [3 marks]",
                "Gastric phase: 60%, stomach distension/peptides, gastrin & histamine [3 marks]",
                "Intestinal phase: 10%, chyme in duodenum, initial stimulation followed by secretin/CCK inhibition [3 marks]",
                "Carbonic anhydrase role: CO2 + H2O -> H+ + HCO3- [2 marks]",
                "Apical H+/K+ ATPase proton pump actively transporting H+ [3 marks]",
                "Basolateral HCO3-/Cl- exchanger and 'alkaline tide' explanation [3 marks]",
                "Pharmacology: PPI irreversibly blocks H+/K+ pump; H2 blocker blocks basolateral H2 receptor [3 marks]"
            ]
        }),
        "explanation": "Remember: The H+/K+ ATPase is the FINAL COMMON PATHWAY of all acid secretagogues (histamine, gastrin, acetylcholine). This is why PPIs are more efficacious than H2 blockers."
    },

    # ----------------------------------------------------
    # PIO 203: Excitable Tissues & Neuro-Muscular
    # ----------------------------------------------------
    {
        "id": "q_secb_pio203_01",
        "topic_id": "top_425e72f32195",
        "course_id": "course_pio203",
        "question_text": "(a) Describe the step-by-step molecular sequence of Excitation-Contraction (E-C) Coupling in skeletal muscle, detailing the roles of T-tubules, Dihydropyridine (DHP) receptors, Ryanodine receptors (RyR), and Sarcoplasmic Reticulum (SR). [10 marks]\n(b) Detail the Cross-Bridge Cycle (Sliding Filament Theory) of muscle contraction, highlighting the binding and hydrolysis of ATP. [6 marks]\n(c) Explain the biochemical mechanism of Rigor Mortis following death. [4 marks]",
        "question_type": "written",
        "difficulty": "exam_standard",
        "options_json": "[]",
        "correct_answer": "(a) Excitation-Contraction Coupling Sequence:\n1. Motor neuron action potential reaches the neuromuscular junction, triggering acetylcholine release and generating an End-Plate Potential (EPP).\n2. Action potential propagates along the sarcolemma and travels deep into the muscle fiber interior via Transverse Tubules (T-tubules).\n3. Depolarization activates voltage-sensitive Dihydropyridine (DHP) receptors located in the T-tubular membrane.\n4. DHP receptors undergo a conformational change that mechanically pulls open coupled Ryanodine Receptors (RyR1 calcium release channels) in the terminal cisternae of the sarcoplasmic reticulum.\n5. Calcium ions ($Ca^{2+}$) flood out from the SR into the sarcoplasm, increasing intracellular $Ca^{2+}$ concentration from 10^-7 M to 10^-5 M.\n6. $Ca^{2+}$ binds to Troponin C on the actin thin filaments.\n7. Troponin undergoes a conformational shift that pulls Tropomyosin away from the myosin-binding sites on actin, exposing them for cross-bridge interaction.\n\n(b) Cross-Bridge Cycle:\n1. Resting/Cocked State: Myosin head has bound ADP and Pi in high-energy conformation.\n2. Attachment: Myosin head binds to the newly exposed active site on actin, forming a cross-bridge.\n3. Power Stroke: Inorganic phosphate (Pi) is released, causing the myosin head to pivot (rotate 45 degrees), sliding the thin actin filament toward the center of the sarcomere (M-line). ADP is then released.\n4. Detachment: A new molecule of ATP binds to the myosin head, causing it to detach from actin.\n5. Re-cocking: ATP is hydrolyzed into ADP and Pi by myosin ATPase, re-energizing the head back to its cocked position.\n\n(c) Rigor Mortis Mechanism:\n- After death, cellular respiration ceases and ATP synthesis stops.\n- Without ATP, the SERCA pump cannot re-sequester $Ca^{2+}$ into the SR, keeping actin binding sites exposed.\n- Crucially, ATP is required to detach the myosin head from the actin filament.\n- In the complete absence of ATP, cross-bridges remain permanently locked in a rigid state (rigor complexes) until proteolytic autolysis of muscle proteins occurs (15 to 24 hours later).",
        "marking_rubric_json": json.dumps({
            "total_marks": 20,
            "key_points": [
                "Sarcolemma action potential propagation down T-tubules [2 marks]",
                "Voltage-sensitive DHP receptor activation [2 marks]",
                "Mechanical uncoupling and opening of Ryanodine Receptors (RyR1) on SR [2 marks]",
                "Calcium efflux into sarcoplasm [1 mark]",
                "Ca2+ binding to Troponin C, moving Tropomyosin off actin binding sites [3 marks]",
                "Cross-bridge cycle: cocked state, attachment, power stroke (Pi release), ATP-mediated detachment [6 marks]",
                "Rigor mortis: lack of ATP prevents myosin detachment, locking cross-bridges permanently [4 marks]"
            ]
        }),
        "explanation": "High Yield Distinction: ATP is needed for both contraction (hydrolysis) AND relaxation (detachment and SERCA pumping). Lack of ATP causes rigor mortis, not immediate flaccidity."
    },
    {
        "id": "q_secb_pio203_02",
        "topic_id": "top_7dcba2a075bc",
        "course_id": "course_pio203",
        "question_text": "(a) Describe the physiological events occurring at the Neuromuscular Junction (NMJ) from the arrival of a nerve impulse to the generation of a muscle action potential. [10 marks]\n(b) Explain the etiology, pathophysiology, and clinical features of Myasthenia Gravis. [6 marks]\n(c) Discuss the mechanism of action of Pyridostigmine / Neostigmine in treating Myasthenia Gravis, and explain why Edrophonium (Tensilon test) was historically used for diagnosis. [4 marks]",
        "question_type": "written",
        "difficulty": "exam_standard",
        "options_json": "[]",
        "correct_answer": "(a) Sequence of Events at the NMJ:\n1. Action potential reaches the presynaptic motor nerve terminal (bouton).\n2. Voltage-gated Calcium channels (N/P-type) open, allowing $Ca^{2+}$ influx into the terminal.\n3. Increased intracellular $Ca^{2+}$ triggers exocytosis of synaptic vesicles containing Acetylcholine (ACh) into the synaptic cleft.\n4. ACh diffuses across the ~20 nm synaptic cleft.\n5. ACh binds to Nicotinic Acetylcholine Receptors (nAChR) on the post-junctional motor end-plate membrane.\n6. nAChR channel opens, allowing massive influx of $Na^+$ and minor efflux of $K^+$.\n7. Influx of positive charges depolarizes the end-plate, generating an End-Plate Potential (EPP).\n8. The EPP spreads locally to adjacent sarcolemma, activating voltage-gated $Na^+$ channels and firing a propagating muscle action potential.\n9. Synaptic ACh is rapidly degraded into choline and acetate by Acetylcholinesterase (AChE) within 1-2 milliseconds, terminating the signal and allowing repolarization.\n\n(b) Myasthenia Gravis:\n- Etiology: Autoimmune disease; strong association with thymic hyperplasia (65%) or thymoma (15%).\n- Pathophysiology: Production of autoantibodies against nicotinic ACh receptors (anti-AChR) on the motor end-plate. Antibodies cause complement-mediated destruction of post-synaptic folds, receptor internalization, and competitive blocking.\n- Clinical Features: Fluctuating fatigable muscle weakness that worsens with repetitive activity and improves with rest. Classically begins with ocular muscles (ptosis, diplopia) and progresses to bulbar (dysarthria, dysphagia) and limb weakness.\n\n(c) Treatment and Diagnosis:\n1. Pyridostigmine / Neostigmine: Reversible acetylcholinesterase inhibitors. By blocking AChE, they prevent the breakdown of ACh, allowing ACh to accumulate in higher concentrations and remain longer in the synaptic cleft, thereby overcoming the deficiency of receptors.\n2. Edrophonium (Tensilon Test): Ultra-short-acting AChE inhibitor. Intravenous administration provides rapid, dramatic temporary improvement in muscle strength (within 30 seconds, lasting 5 minutes), confirming myasthenic etiology.",
        "marking_rubric_json": json.dumps({
            "total_marks": 20,
            "key_points": [
                "Nerve terminal depolarization & voltage-gated Ca2+ entry [2 marks]",
                "ACh exocytosis into synaptic cleft [2 marks]",
                "ACh binding to nicotinic ACh receptors (nAChR) on end-plate [2 marks]",
                "Na+ influx generating End-Plate Potential (EPP) and action potential [2 marks]",
                "ACh breakdown by Acetylcholinesterase (AChE) [2 marks]",
                "Myasthenia Gravis: autoimmune anti-AChR antibodies, post-synaptic fold destruction [3 marks]",
                "Clinical hallmark: fatigable weakness (ptosis, diplopia, worse with use, better with rest) [3 marks]",
                "AChE inhibitors (pyridostigmine) action: increases ACh availability in synaptic cleft [2 marks]",
                "Edrophonium (Tensilon) short-acting rapid diagnostic test [2 marks]"
            ]
        }),
        "explanation": "Examiner Favorite: Distinguish Myasthenia Gravis (post-synaptic nAChR antibodies, weakness worsens with exercise) from Lambert-Eaton Myasthenic Syndrome (pre-synaptic Ca2+ channel antibodies, strength improves with exercise)."
    },

    # ----------------------------------------------------
    # BCH 201: General Biochemistry
    # ----------------------------------------------------
    {
        "id": "q_secb_bch201_01",
        "topic_id": "top_a5d0e63e1318",
        "course_id": "course_bch201",
        "question_text": "(a) Outline the ten enzymatic reactions of the Glycolytic pathway (Embden-Meyerhof pathway), clearly identifying the three irreversible, rate-limiting regulatory steps. [10 marks]\n(b) Calculate the net ATP yield from the complete oxidation of one mole of glucose to pyruvate under aerobic conditions vs lactate under anaerobic conditions. [6 marks]\n(c) Explain the clinical relevance of anaerobic glycolysis in mature erythrocytes and actively contracting skeletal muscle. [4 marks]",
        "question_type": "written",
        "difficulty": "exam_standard",
        "options_json": "[]",
        "correct_answer": "(a) Ten Steps of Glycolysis:\n[Preparatory Phase - Consumes 2 ATP]\n1. Glucose -> Glucose-6-Phosphate (Hexokinase/Glucokinase) [*Irreversible Step 1* - Consumes 1 ATP]\n2. Glucose-6-Phosphate <-> Fructose-6-Phosphate (Phosphoglucose Isomerase)\n3. Fructose-6-Phosphate -> Fructose-1,6-Bisphosphate (Phosphofructokinase-1 / PFK-1) [*Irreversible Step 2 - Committed/Rate-limiting Step* - Consumes 1 ATP]\n4. Fructose-1,6-Bisphosphate <-> Dihydroxyacetone phosphate (DHAP) + Glyceraldehyde-3-Phosphate (G3P) (Aldolase)\n5. DHAP <-> G3P (Triose Phosphate Isomerase)\n\n[Payoff Phase - Multiplied by 2]\n6. G3P + Pi + NAD+ <-> 1,3-Bisphosphoglycerate (1,3-BPG) + NADH + H+ (Glyceraldehyde-3-Phosphate Dehydrogenase)\n7. 1,3-BPG + ADP <-> 3-Phosphoglycerate + ATP (Phosphoglycerate Kinase) [Substrate-level phosphorylation: +2 ATP]\n8. 3-Phosphoglycerate <-> 2-Phosphoglycerate (Phosphoglycerate Mutase)\n9. 2-Phosphoglycerate <-> Phosphoenolpyruvate (PEP) + H2O (Enolase)\n10. PEP + ADP -> Pyruvate + ATP (Pyruvate Kinase) [*Irreversible Step 3* - Substrate-level phosphorylation: +2 ATP]\n\nThree Irreversible Steps:\n- Step 1: Hexokinase / Glucokinase\n- Step 3: Phosphofructokinase-1 (PFK-1, the master regulatory enzyme)\n- Step 10: Pyruvate Kinase\n\n(b) Net ATP Calculation:\n1. Aerobic Glycolysis (per glucose molecule):\n- ATP consumed: -2 ATP (steps 1 & 3)\n- ATP produced by substrate-level phosphorylation: +4 ATP (steps 7 & 10)\n- Net substrate-level ATP = +2 ATP\n- In addition, 2 NADH produced in step 6 yield 3 to 5 ATP via malate-aspartate shuttle (2.5 ATP each = 5) or glycerol-3-phosphate shuttle (1.5 ATP each = 3).\n- Total Aerobic Net Yield = 7 ATP (or 5 ATP depending on shuttle).\n\n2. Anaerobic Glycolysis:\n- Net ATP = +2 ATP.\n- The 2 NADH produced in step 6 are reoxidized back to NAD+ by Lactate Dehydrogenase (Pyruvate + NADH -> Lactate + NAD+), preventing NADH entry into the electron transport chain.\n\n(c) Clinical Relevance:\n1. Mature Erythrocytes: Lack mitochondria; they depend 100% on anaerobic glycolysis to lactate for all cellular ATP to run the Na+/K+ ATPase pump and maintain membrane integrity.\n2. Contracting Skeletal Muscle: During intense exercise, oxygen demand outstrips supply; anaerobic glycolysis generates rapid ATP, with lactate accumulating and contributing to muscle fatigue and the Cori cycle.",
        "marking_rubric_json": json.dumps({
            "total_marks": 20,
            "key_points": [
                "Full sequence of 10 enzymes and intermediates [4 marks]",
                "3 irreversible steps: Hexokinase, PFK-1 (master regulator), Pyruvate Kinase [3 marks]",
                "Preparatory phase consumes 2 ATP; payoff produces 4 ATP [3 marks]",
                "Aerobic net ATP calculation: 2 net ATP + 2 NADH (5 ATP) = 7 ATP [3 marks]",
                "Anaerobic net ATP calculation: 2 net ATP (NADH consumed by LDH) [3 marks]",
                "Erythrocyte reliance on glycolysis (zero mitochondria) [2 marks]",
                "Muscle anaerobic glycolysis and lactate accumulation [2 marks]"
            ]
        }),
        "explanation": "Exam Trap: PFK-1 is allosterically activated by Fructose-2,6-bisphosphate and AMP, and inhibited by ATP and Citrate."
    },
    {
        "id": "q_secb_bch201_02",
        "topic_id": "top_4c2a875b1943",
        "course_id": "course_bch201",
        "question_text": "(a) Differentiate between Transamination and Oxidative Deamination in amino acid catabolism, stating the key enzymes and cofactors involved. [8 marks]\n(b) Describe the five enzymatic steps of the Urea Cycle, noting their intracellular compartmentalization (Mitochondria vs Cytosol). [8 marks]\n(c) Explain the biochemical basis of Hyperammonemia and describe two symptoms and the emergency management of urea cycle disorders. [4 marks]",
        "question_type": "written",
        "difficulty": "exam_standard",
        "options_json": "[]",
        "correct_answer": "(a) Transamination vs Oxidative Deamination:\n1. Transamination:\n- Definition: Transfer of an amino group (-NH2) from an amino acid to an alpha-keto acid (usually alpha-ketoglutarate), converting the original amino acid into its alpha-keto acid and forming Glutamate.\n- Enzymes: Aminotransferases / Transaminases (e.g., AST/SGOT, ALT/SGPT).\n- Cofactor: Pyridoxal Phosphate (PLP), active form of Vitamin B6.\n- No free ammonia ($NH_3$) is liberated; amino groups are funneled into Glutamate.\n\n2. Oxidative Deamination:\n- Definition: Removal of the amino group from Glutamate as free ammonia ($NH_4^+$) with regeneration of alpha-ketoglutarate.\n- Enzyme: Glutamate Dehydrogenase (GDH), located exclusively in the mitochondrial matrix.\n- Cofactors: Uses NAD+ (for oxidative deamination) or NADP+ (for reductive amination).\n- Directly liberates toxic free ammonia for entry into the urea cycle.\n\n(b) Urea Cycle Steps & Compartmentalization (Mnemonic: Ordinary Careless People Also Argue for Urea):\n[Mitochondrial Matrix - 2 Steps]\n1. Synthesis of Carbamoyl Phosphate: $NH_4^+ + HCO_3^- + 2 ATP ->$ Carbamoyl Phosphate + 2 ADP + Pi.\n- Enzyme: Carbamoyl Phosphate Synthetase I (CPS-I) [*Rate-limiting step, allosterically activated by N-acetylglutamate*].\n2. Formation of Citrulline: Carbamoyl phosphate + Ornithine -> Citrulline + Pi.\n- Enzyme: Ornithine Transcarbamylase (OTC). Citrulline is transported out into the cytosol.\n\n[Cytosol - 3 Steps]\n3. Synthesis of Argininosuccinate: Citrulline + Aspartate + ATP -> Argininosuccinate + AMP + PPi.\n- Enzyme: Argininosuccinate Synthetase (ASS).\n4. Cleavage of Argininosuccinate: Argininosuccinate -> Arginine + Fumarate.\n- Enzyme: Argininosuccinate Lyase (ASL). Fumarate links the urea cycle to the TCA cycle (Krebs Bicycle).\n5. Cleavage of Arginine to form Urea: Arginine + H2O -> Urea + Ornithine.\n- Enzyme: Arginase. Ornithine is transported back into mitochondria to restart the cycle.\n\n(c) Hyperammonemia:\n- Mechanism: Deficiency of any urea cycle enzyme (most commonly OTC) blocks ammonia clearance. Ammonia easily crosses the blood-brain barrier. In brain astrocytes, ammonia combines with alpha-ketoglutarate to form glutamate, and glutamate combines with ammonia to form glutamine via glutamine synthetase.\n- Consequence: Depletion of alpha-ketoglutarate shuts down the TCA cycle in neurons, while glutamine accumulation causes osmotic swelling of astrocytes and cerebral edema.\n- Symptoms: Lethargy, vomiting, flapping tremor (asterixis), slurred speech, seizures, coma.\n- Management: Protein-restricted diet, lactulose (acidifies colon to trap $NH_4^+$), sodium benzoate or sodium phenylbutyrate (conjugate glycine and glutamine for renal excretion), hemodialysis in acute crisis.",
        "marking_rubric_json": json.dumps({
            "total_marks": 20,
            "key_points": [
                "Transamination: transfer of amino group to alpha-ketoglutarate, PLP/B6 cofactor, no free ammonia [4 marks]",
                "Oxidative deamination: Glutamate dehydrogenase, mitochondrial, releases free NH3 [4 marks]",
                "Urea Step 1 (Mito): CPS-I with N-acetylglutamate activator (rate-limiting) [2 marks]",
                "Urea Step 2 (Mito): OTC (Ornithine + Carbamoyl P -> Citrulline) [2 marks]",
                "Urea Steps 3-5 (Cyto): Argininosuccinate synthetase, Lyase (Fumarate release), Arginase (Urea + Ornithine) [4 marks]",
                "Hyperammonemia mechanism: alpha-ketoglutarate depletion + astrocyte glutamine osmotic edema [2 marks]",
                "Clinical signs: asterixis, vomiting, coma; treatment with low protein, phenylbutyrate, hemodialysis [2 marks]"
            ]
        }),
        "explanation": "Remember: The two nitrogens of urea come from two different sources: one from free ammonia ($NH_4^+$) via CPS-I, and one from Aspartate in Step 3."
    }
]

def populate_section_b():
    print(f"Connecting to database at {DB_PATH}...")
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()

    inserted = 0
    updated = 0

    for q in QUESTIONS:
        existing = cursor.execute("SELECT id FROM questions WHERE id = ?", (q["id"],)).fetchone()
        if existing:
            cursor.execute("""
                UPDATE questions SET
                    topic_id = ?,
                    course_id = ?,
                    question_text = ?,
                    question_type = ?,
                    difficulty = ?,
                    options_json = ?,
                    correct_answer = ?,
                    explanation = ?,
                    marking_rubric_json = ?
                WHERE id = ?
            """, (
                q["topic_id"], q["course_id"], q["question_text"], q["question_type"],
                q["difficulty"], q["options_json"], q["correct_answer"], q["explanation"],
                q["marking_rubric_json"], q["id"]
            ))
            updated += 1
        else:
            cursor.execute("""
                INSERT INTO questions (
                    id, topic_id, course_id, question_text, question_type,
                    difficulty, options_json, correct_answer, explanation,
                    marking_rubric_json, source_reference
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                q["id"], q["topic_id"], q["course_id"], q["question_text"], q["question_type"],
                q["difficulty"], q["options_json"], q["correct_answer"], q["explanation"],
                q["marking_rubric_json"], "Section B Written Paper II Examination Bank"
            ))
            inserted += 1

    conn.commit()

    total_q = cursor.execute("SELECT count(*) FROM questions").fetchone()[0]
    total_written = cursor.execute("SELECT count(*) FROM questions WHERE question_type = 'written'").fetchone()[0]
    conn.close()

    print(f"Section B questions processed: {inserted} inserted, {updated} updated.")
    print(f"Total questions in bank: {total_q} ({total_written} written essay questions).")

if __name__ == "__main__":
    populate_section_b()
