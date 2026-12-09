# test_pdf_read.py
# Check karta hai ki pdfplumber hamari banayi PDF se text padh pa raha hai ya nahi.

import pdfplumber
from app.config import SAMPLE_REPORTS_DIR

pdf_path = SAMPLE_REPORTS_DIR / "sample_report_2.pdf"

with pdfplumber.open(pdf_path) as pdf:
    text = pdf.pages[0].extract_text()

print(text)