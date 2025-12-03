<h1 align="center">🧠 AI Medical–Fitness–Nutrition Assistant</h1>

<p align="center">
  An AI-powered assistant that connects <b>medical reports</b>, <b>fitness coaching</b>, and <b>grocery / nutrition analysis</b><br/>
  built with <b>Python</b>, <b>Streamlit</b>, and <b>Google ADK (Gemini)</b>.
</p>

---

## 🌟 Overview

This project is an end-to-end AI assistant that helps a user with:

- 🏥 **Medical** – analyze X-rays, lab PDFs, and build a human-readable health timeline  
- 💪 **Fitness** – suggest workouts that respect the medical history  
- 🥫 **Grocery / Food** – interpret food images / text and give health-aware feedback  

It uses a **master orchestrator agent** that routes every input:

- To **medical_agent** if it’s about reports / tests / symptoms
- To **fitness_agent** if it’s about workouts / gym / exercises
- To **grocery_agent** if it’s about food / ingredients / “is this healthy?”
- Or responds as general chat for everything else

All of this is exposed through a simple **Streamlit UI**.

---

## 🧩 Architecture

### Core components

- `app_orchestrator.py`
  - Defines `orchestrator_agent` (master router)
  - Uses tools:
    - `route_text(text)` – classify user text → FITNESS / MEDICAL / GROCERY / GENERAL
    - `route_file(path)` – classify files → MEDICAL_REPORT / LAB_REPORT / GROCERY_IMAGE / NON_HEALTH_FILE
  - Dispatches to:
    - `medical_agent`
    - `fitness_agent`
    - `grocery_agent`

- `my_agents/medical_agent.py`
  - Processes:
    - X-ray / imaging files (JPG, PNG)
    - Lab PDFs (blood tests, glucose reports, etc.)
  - Writes structured rows into `data/health_records.csv`
  - Maintains a natural-language medical history in  
    `data/medical_master_summary.txt`

- `my_agents/fitness_agent.py`
  - Always calls `get_medical_master_summary`
  - Generates **workout plans** based on:
    - fractures / heart issues / lung issues
    - sugar trends, anemia, platelets, etc.
  - Output format:
    1. Brief health summary  
    2. Recommended workout plan  
    3. Things to avoid or modify  
    4. Safety warnings & when to see a doctor  

- `my_agents/grocery_agent.py`
  - Works with:
    - Raw text questions (e.g., “is 1kg sugar per day ok?”)
    - Food product images (chips, snacks, labels, etc.)
  - Extracts nutrition / ingredients, gives health-aware comments.

- `tools/medical_tools.py`
  - OCR and parsing of:
    - PDFs (PyMuPDF)
    - Images (OpenCV + Tesseract)
  - `medical_json_from_text()` → flattens lab / imaging text into JSON
  - `save_row_to_csv()` → appends to `data/health_records.csv`
  - `update_master_feedback()` → updates `data/medical_master_summary.txt`
    with short, doctor-style summaries.

- `tools/classifiers.py`
  - `route_text()` – calls Gemini to classify text
  - `route_file()` – calls Gemini (vision) to classify images/PDFs

- `main.py`
  - Wraps the ADK `InMemoryRunner`
  - Provides `ai_process_input(user_input: str)` for the UI
  - Handles async safely and extracts the final human-readable answer.

- `streamlit_app.py`
  - Frontend:
    - Chat-style interface (You / Assistant)
    - Text box for questions
    - File uploader that sends `FILE_PATH=...` into the orchestrator

---

## 📁 Project Structure

```text
agentai/
├─ app_orchestrator.py
├─ main.py
├─ streamlit_app.py
├─ config.py                # reads GOOGLE_API_KEY etc. (NOT committed)
├─ .env                     # secrets (NOT committed)
├─ requirements.txt
├─ data/
│  ├─ health_records.csv    # structured medical history
│  └─ medical_master_summary.txt  # timeline / summaries
├─ my_agents/
│  ├─ medical_agent.py
│  ├─ fitness_agent.py
│  └─ grocery_agent.py
├─ tools/
│  ├─ classifiers.py
│  └─ medical_tools.py
├─ user_uploads/            # uploaded images/PDFs
└─ .venv/                   # virtualenv (ignored)
