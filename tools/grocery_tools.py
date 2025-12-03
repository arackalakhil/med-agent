# grocery helper tools
import os
import mimetypes
from google import genai
from google.genai import types
from config import GOOGLE_API_KEY
client = genai.Client(api_key=GOOGLE_API_KEY)

from tools.classifiers import fix_mime_type
HEALTH_TXT_PATH = "data/medical_master_summary.txt"
# ============================================================
# TOOL: get_medical_summary
# ============================================================

def _get_medical_summary_impl():
    if os.path.exists(HEALTH_TXT_PATH):
        with open(HEALTH_TXT_PATH, "r") as f:
            return f.read()
    return "No medical history available."


def get_medical_summary() -> str:
    return _get_medical_summary_impl()


# ============================================================
# TOOL: extract text from food image
# ============================================================

def _extract_text_from_food_image_impl(path):
    print("🥫 _extract_text_from_food_image_impl called with:", path)

    if not os.path.exists(path):
        return "ERROR: file does not exist"

    with open(path, "rb") as f:
        img_bytes = f.read()

    resp = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[
            """
You are an OCR engine for grocery products.
Extract ONLY:
- Ingredients text
- Nutrition information (calories, sugar, fat, protein, etc.)
- Serving size
Return everything as plain text. No explanation.
""",
            types.Part.from_bytes(
                data=img_bytes,
                mime_type=fix_mime_type(path)
            )
        ]
    )

    if resp and resp.text:
        return resp.text.strip()

    return "NO_TEXT_EXTRACTED"


def extract_text_from_food_image(file_path: str) -> str:
    return _extract_text_from_food_image_impl(file_path)


# ============================================================
# TOOL: extract nutrition numbers from text
# ============================================================

def _extract_nutrition_from_text_impl(text):
    prompt = f"""
Extract nutritional values from the following text.
Return JSON with keys if possible:
calories, sugar, fat, protein, carbs, fiber, sodium, ingredients.

Return ONLY JSON.
TEXT: \"\"\"{text}\"\"\"
"""
    resp = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    raw = resp.text.strip()

    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()

    return raw


def extract_nutrition_from_text(text: str) -> str:
    return _extract_nutrition_from_text_impl(text)
