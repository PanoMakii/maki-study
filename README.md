# MAKI Study: Personal Academic Notebook & Examination Preparation System

**Field of Study:** Medical Radiography & Associated Pre-Clinical Sciences  
**Primary Engine:** Google Gemini Flash API (Free Tier) & Local Deterministic Engine  
**Database:** SQLite WAL (Local-First Offline Storage)  
**Design Philosophy:** Realistic Lined Academic Notebook (Clean, Minimal, Zero Cognitive Overload)  
**Target Examinations:** 200-Level Professional Radiography & Pre-Clinical Board Exams  

---

## 🚀 Quick Start

### Option 1: Standalone Unified App (Recommended)
Double-click `run_app.bat` or run:
```bash
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```
Open **[http://localhost:8000](http://localhost:8000)** in your browser.

### Option 2: Full Development Mode (Live Hot-Reloading)
Double-click `start_dev.bat` or run:
- **Terminal 1 (Backend):** `cd backend && python -m uvicorn app.main:app --reload`
- **Terminal 2 (Frontend):** `cd frontend && npm run dev`
Open **[http://localhost:5173](http://localhost:5173)** in your browser.

### Mobile Access (Study on Your Phone / Tablet)
Connect your mobile device and laptop to the same Wi-Fi network, locate your laptop's local IP address (e.g., `192.168.1.50`), and open:
`http://192.168.1.50:8000`

---

## 🔑 Setup & Free Gemini API Key

1. Clone the repository:
   ```bash
   git clone https://github.com/PanoMakii/maki-study.git
   cd maki-study
   ```
2. Copy the environment configuration template:
   ```bash
   cp backend/.env.example backend/.env
   ```
3. Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey).
4. Edit `backend/.env` and paste your key:
   ```env
   GEMINI_API_KEY=your_actual_key_here
   GEMINI_MODEL=gemini-2.5-flash
   ```
5. Install dependencies:
   - **Backend:** `pip install -r backend/requirements.txt`
   - **Frontend:** `cd frontend && npm install && npm run build`

*Note: The application operates 100% offline using the built-in SQLite database (553 past questions, 196 flashcards, 24 anatomical diagrams, and complete syllabus notes) even without an API key!*

---

## 📓 Core Learning & Examination Subsystems

### 1. The Academic Notebook & In-App Google Drive PDF Reader
- Realistic lined paper aesthetic (`#FAF6EE` parchment, margin rule, handwritten headings, spiral spine).
- Dual viewing engines: **Google Drive Cloud Embed** (`https://drive.google.com/file/d/.../preview`) and **Local Vault PDF Streaming** (`/api/documents/{id}/pdf`) with zero download friction.
- Reading mode switcher: *Notebook Mode*, *Clean Reading*, and *Revision Pack*.

### 2. Examination Hall Simulator (Paper I & Paper II)
- **Paper I (CBT Hall):** Timed multi-disciplinary MCQ examination with realistic negative marking diagnostics, navigation grid, question flagging, and instant weak-topic breakdown.
- **Paper II (Theory & Essay Hall):** 24 structured Section B written essay questions across Radiography, Anatomy, and Physiology with official point-by-point university marking scheme rubrics.

### 3. Practical Spotter Bell-Ringer (OSPE / Station Exam)
- 60-second timed carousel stations with native Web Audio synthesized double brass bell chime.
- Dual testing modes: Rapid-fire Multiple Choice vs Clinical Free-Text identification.
- University classification scoring (Distinction, Credit, Pass, Fail).

### 4. Spaced Repetition Leitner Deck & Anki Export
- 196 active clinical flashcards across 5 Leitner review boxes with 3D tactile card flip.
- One-click export to **Anki** (`.txt` formatted with HTML tags, subheadings, and lecturer mnemonics) ready for AnkiMobile (iOS) or AnkiDroid (Android).

### 5. Target CGPA Forecaster
- Official Nigerian university 5.0 grading scale calculator ($A = 5, B = 4, C = 3, D = 2, E = 1, F = 0$).
- Real-time simulation of target GPAs and degree classifications (First Class, Second Class Upper, Second Class Lower).

### 6. Visual Anatomical & Clinical Atlas
- 24 high-resolution annotated clinical figures and anatomical diagrams from prescribed textbooks (*Clark's Positioning*, *Clark's Physics*, *Langman's Embryology*).

### 7. Parchment Night Mode & Minimal Clean Design
- Low-eye-strain warm charcoal parchment theme (`#181614` background, aged ink typography) for late-night ward or library revision.
- Pure interface typography with zero gratuitous icons or AI SaaS clutter.

---

## 📚 Curriculum & Course Codes

- **RDG 201:** Radiographic Foundations, Radiation Protection & Patient Care
- **RDG 202:** Clinical Radiographic Practice & Techniques
- **ANA 201:** General & Gross Human Anatomy (Upper Limb & Thorax)
- **ANA 202:** Histology & Cytology (Cell Membrane & Epithelia)
- **ANA 203:** Systemic Anatomy & Medical Embryology (Gametogenesis & Teratology)
- **BCH 201:** Medical Biochemistry (Carbohydrates, Lipids, Amino Acids & Metabolism)
- **PIO 201:** Blood, Hematology & Cardiovascular Physiology
- **PIO 202:** Gastrointestinal Physiology & Nutrition
- **PIO 203:** Neurophysiology, Excitable Tissues & Muscle Biophysics
- **REFERENCE:** Core Textbooks (*Clark's Essential Physics*, *Clark's Positioning 13th Ed*, *Patient Care in Imaging 7th Ed*)

---

## 🧪 Verification & Testing

Verify all 14 backend and frontend subsystems with:
```bash
python backend/scripts/verify_all.py
```
Outputs exit code `0` when all endpoints, generators, scorers, and PWA mounts pass.
