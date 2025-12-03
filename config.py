import os
from dotenv import load_dotenv
import google.generativeai as genai
from google.genai import types

# Load variables from .env file
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise Exception("❗ GOOGLE_API_KEY not found in environment or .env file. Check .env.")

genai.configure(api_key=GOOGLE_API_KEY)

retry_config = types.HttpRetryOptions(
    attempts=5,
    exp_base=7,
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504],
)
