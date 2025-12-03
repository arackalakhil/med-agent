# image & text classification
import mimetypes
from google import genai
from google.genai import types
from config import GOOGLE_API_KEY
from config import GOOGLE_API_KEY
from config import GOOGLE_API_KEY

client = genai.Client(api_key=GOOGLE_API_KEY) 

def fix_mime_type(filename):
    mime, _ = mimetypes.guess_type(filename)
    return mime or "application/octet-stream"


# -------------------------
# TEXT CLASSIFICATION
# -------------------------
def route_text(text: str) -> str:
    print(f"🔍 route_text() RECEIVED:", text)

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"""
You are a classifier for user text.

Classify into ONLY ONE:
FITNESS_QUERY
MEDICAL_QUERY
GROCERY_QUERY
GENERAL_QUERY

Definitions:
FITNESS_QUERY → workout questions, gym, exercises
MEDICAL_QUERY → symptoms, injury, disease, test results
GROCERY_QUERY → nutrition info, ingredient lists, food items,eating patterns, calories, restrictions,food nutrition, diet health impact, calories, sugar, fat, sodium, ingredients,
  “is this food healthy”, “can I eat this daily”, “is this harmful”, lifestyle diet advice
GENERAL_QUERY → unrelated chat

User: "{text}"

Respond only with the label.
"""
    )

    label = response.text.strip().upper()
    print("🔍 TEXT CLASSIFIED AS:", label)
    return label



# -------------------------
# FILE CLASSIFICATION — using stored file path
# -------------------------
def route_file(file_path: str) -> str:
    print(f"📄 route_file() RECEIVED PATH:", file_path)

    mime = fix_mime_type(file_path)

    # load binary bytes
    with open(file_path, "rb") as f:
        img_bytes = f.read()

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[
            """
You are a STRICT classifier of health-related images and documents.
Classify into ONLY ONE:
MEDICAL_REPORT
LAB_REPORT
GROCERY_IMAGE
NON_HEALTH_FILE

Rules:
- X-ray, MRI, CT → MEDICAL_REPORT
- If shows bones, chest, lungs, skeleton → MEDICAL_REPORT
- If grayscale scan of body → MEDICAL_REPORT

- Blood values, hemoglobin, RBC/WBC sheet → LAB_REPORT

- Packaged food, chips, cookies, ingredients, nutrition → GROCERY_IMAGE

- People, pets, random scenery → NON_HEALTH_FILE

Return ONLY the label.
""",
            types.Part.from_bytes(
                data=img_bytes,
                mime_type=mime
            )
        ]
    )

    label = response.text.strip().upper()
    print("📄 FINAL FILE CLASS LABEL =", label)
    return label
