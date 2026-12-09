# check_setup.py
# Ye chhota script check karta hai ki setup sahi hai ya nahi.

from app.config import GEMINI_API_KEY, RAW_DIR, SAMPLE_REPORTS_DIR, INDEX_DIR

print("Python setup OK")

# API key mili ya nahi
if GEMINI_API_KEY and GEMINI_API_KEY != "yahan_apni_gemini_key_paste_karo":
    print("Gemini API key mili: OK")
else:
    print("Gemini API key NAHI mili. .env file check karo.")

# Folders exist karte hain ya nahi
for folder in [RAW_DIR, SAMPLE_REPORTS_DIR, INDEX_DIR]:
    print(f"{folder.name} folder:", "OK" if folder.exists() else "MISSING")

# Libraries import ho rahi hain ya nahi
import sentence_transformers, faiss, fastapi, pdfplumber, bs4, requests
print("Saari libraries import ho gayi: OK")