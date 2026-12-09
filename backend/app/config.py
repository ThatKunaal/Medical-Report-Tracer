# config.py
# Is file mein project ki saari settings ek hi jagah rakhi hain.
# Baaki files yahin se settings import karengi.

import os
from pathlib import Path
from dotenv import load_dotenv

# .env file se secret values load karo
load_dotenv()

# --- Folder paths ---
BASE_DIR = Path(__file__).resolve().parent.parent      # backend/ folder
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"                              # downloaded pages yahan jaayenge
SAMPLE_REPORTS_DIR = DATA_DIR / "sample_reports"        # synthetic reports yahan
INDEX_DIR = DATA_DIR / "index"                          # FAISS index yahan save hoga

# --- Model settings ---
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# --- Gemini API ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

# --- Safety disclaimer (har answer ke saath jaayega) ---
DISCLAIMER = "Educational only, consult a doctor."