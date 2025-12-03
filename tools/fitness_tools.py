# fitness helper tools
import os
from google import genai

HEALTH_TXT_PATH = "data/medical_master_summary.txt"
def get_medical_master_summary():
    """
    Read the long-term medical summary text.
    If it doesn't exist, return 'NO_HISTORY'.
    """
    if not os.path.exists(HEALTH_TXT_PATH):
        return "NO_HISTORY"

    try:
        with open(HEALTH_TXT_PATH, "r", encoding="utf-8") as f:
            text = f.read().strip()
        return text if text else "NO_HISTORY"
    except Exception as e:
        return f"ERROR_READING_SUMMARY: {e}"

