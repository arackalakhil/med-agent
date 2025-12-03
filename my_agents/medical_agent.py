# medical agent code here
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.tools.agent_tool import AgentTool
from google.genai import types
from typing import List
from config import retry_config
from tools.medical_tools import (
    medical_json_from_text,
    save_row_to_csv,
    update_master_feedback,
    process_medical_file
)

medical_agent = LlmAgent(
    name="medical_agent",
    model=Gemini(model="gemini-2.5-flash-lite", retry_options=retry_config),
    instruction="""
You are a MEDICAL DATA AGGREGATOR, not a chat assistant.

You will ONLY be called by another agent or system.

Your job:
- When given plain medical text (lab or imaging description),
  call medical_json_from_text(), save_row_to_csv(), update_master_feedback().
- When given a file path, call process_medical_file(file_path).
- Then RETURN ONLY the latest feedback string from update_master_feedback()
  or a short message about what was stored.

DO NOT ask the user questions.
DO NOT provide diagnoses.
DO NOT explain your internal steps.
- You return ONLY a natural-language sentence such as:
‘X-ray stored and summary updated’
‘Blood test stored’

""",
    tools=[
        medical_json_from_text,
        save_row_to_csv,
        update_master_feedback,
        process_medical_file,
    ],
)
