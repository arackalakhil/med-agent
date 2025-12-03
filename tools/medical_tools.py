# ================================
#  MEDICAL HELPER TOOLS — OPTIMIZED
# ================================
import os
import json
import pandas as pd
from datetime import datetime
import mimetypes
from google import genai
from google.genai import types
from config import GOOGLE_API_KEY

client = genai.Client(api_key=GOOGLE_API_KEY)

HEALTH_CSV_PATH = "data/health_records.csv"
HEALTH_TXT_PATH = "data/medical_master_summary.txt"


# -------------------------------------------------------------
# Extract text from PDF or image
# -------------------------------------------------------------
def extract_text_from_file(filepath: str) -> str:
    ext = filepath.lower()

    try:
        if ext.endswith(".pdf"):
            import fitz
            doc = fitz.open(filepath)
            text = "".join([page.get_text() for page in doc])
            return text.strip() or "NO_TEXT_FOUND"

        elif ext.endswith((".jpg", ".jpeg", ".png")):
            import cv2
            import pytesseract
            img = cv2.imread(filepath)
            if img is None:
                return "IMAGE_READ_ERROR"
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            return pytesseract.image_to_string(gray).strip() or "NO_TEXT_FOUND"

        else:
            return "UNSUPPORTED_FILETYPE"

    except Exception as e:
        return f"OCR_ERROR: {e}"


# -------------------------------------------------------------
# Convert raw text → FLAT JSON row for CSV
# -------------------------------------------------------------
def medical_json_from_text(text: str) -> str:
    prompt = f"""
Convert the following medical text into a SINGLE FLAT JSON OBJECT.

Text:
\"\"\"{text}\"\"\"

Rules:
- "source": LAB / XRAY / MRI / CT / SCAN / OTHER
- Extract only values clearly present (glucose, WBC, RBC, HGB, cholesterol, iron, creatinine, etc.)
- For imaging → include a single key: "finding"
- JSON only. No explanation. No markdown.
"""

    resp = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )

    raw = resp.text.strip()

    # clean markdown wrappers
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()

    return raw


# -------------------------------------------------------------
# Save one row into CSV
# -------------------------------------------------------------
def save_row_to_csv(row_json: str) -> str:
    print("💾 save_row_to_csv:", row_json)

    try:
        d = json.loads(row_json)
    except Exception as e:
        return f"ERROR: invalid JSON in save_row_to_csv: {e}"

    d["timestamp"] = datetime.now().isoformat()

    # CASE 1 — file does not exist OR file is empty
    if (not os.path.exists(HEALTH_CSV_PATH)) or os.path.getsize(HEALTH_CSV_PATH) < 10:
        print("📄 CSV does not exist or is empty → creating new one")
        df = pd.DataFrame([d])
        df.to_csv(HEALTH_CSV_PATH, index=False)
        return "ROW_SAVED"

    # CASE 2 — CSV contains valid data
    try:
        df = pd.read_csv(HEALTH_CSV_PATH)
    except:
        print("⚠ CSV corrupted or unreadable — recreating")
        df = pd.DataFrame([d])
        df.to_csv(HEALTH_CSV_PATH, index=False)
        return "ROW_SAVED"

    for k in d.keys():
        if k not in df.columns:
            df[k] = None

    df = pd.concat([df, pd.DataFrame([d])], ignore_index=True)
    df.to_csv(HEALTH_CSV_PATH, index=False)
    return "ROW_SAVED"


# -------------------------------------------------------------
# Update master summary (ALWAYS adds a new entry)
# -------------------------------------------------------------
def update_master_feedback(row_json: str) -> str:
    try:
        new_data = json.loads(row_json)
    except Exception as e:
        return f"ERROR: invalid JSON: {e}"

    # Load CSV for previous data
    df = pd.read_csv(HEALTH_CSV_PATH) if os.path.exists(HEALTH_CSV_PATH) else pd.DataFrame()
    prev = df.iloc[-2].to_dict() if len(df) > 1 else None

    interpret_prompt = f"""
You are a clinical medical summarization AI.

Summarize the NEW medical data in 2–4 sentences:

NEW:
{new_data}

PREVIOUS:
{prev}

Rules:
- Do NOT list all numeric values.
- Mention only abnormal or changed values.
- If overall normal → state “overall normal”.
- If imaging → describe the finding briefly.
- If glucose changes → mention improvement/worsening.
- Do NOT add disclaimers.
- Medical tone only.
"""

    summary = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=interpret_prompt,
    ).text.strip()

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    entry = f"{timestamp} — {summary}"

    # APPEND — always write a new line
    with open(HEALTH_TXT_PATH, "a", encoding="utf-8") as f:
        f.write(entry + "\n")

    return entry


# -------------------------------------------------------------
# Process any medical file (PDF / X-ray / scans)
# -------------------------------------------------------------
def process_medical_file(file_path: str) -> str:

    # cleanup input
    if file_path.startswith("FILE_PATH="):
        file_path = file_path.replace("FILE_PATH=", "").strip().strip('"').strip("'")

    ext = file_path.lower()

    # -------- Image Case (X-ray etc.) --------
    if ext.endswith((".jpg", ".jpeg", ".png")):
        img_bytes = open(file_path, "rb").read()

        result = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=[
                "You are a medical radiology assistant. Describe abnormalities in professional radiology language.",
                types.Part.from_bytes(data=img_bytes, mime_type="image/jpeg"),
            ]
        )

        finding = result.text.strip() if result and result.text else "No visible abnormalities detected"

        row_json = json.dumps({"source": "XRAY", "finding": finding})
        save_row_to_csv(row_json)
        return update_master_feedback(row_json)

    # -------- PDF Case --------
    if ext.endswith(".pdf"):
        text = extract_text_from_file(file_path)
        json_row = medical_json_from_text(text)
        save_row_to_csv(json_row)
        return update_master_feedback(json_row)

    return "Unsupported file type."
