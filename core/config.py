# config.py
import os
from dotenv import load_dotenv

load_dotenv()

def load_gemini_config():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in .env")
    return {"api_key": api_key}
