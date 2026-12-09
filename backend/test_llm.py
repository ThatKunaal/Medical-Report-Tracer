# test_llm.py
# LLM ko 3 asli terms aur 2 "trap" cases par test karta hai.

import time

from app.retriever import retrieve
from app.llm import explain_term

# (term, value, unit, reference range, status)
real_cases = [
    ("Hemoglobin", 9.8, "g/dL", "12.0 - 15.5", "low"),
    ("HbA1c", 6.1, "%", "< 5.7", "high"),
    ("Creatinine", 0.9, "mg/dL", "0.7 - 1.3", "normal"),
]

for term, value, unit, ref_range, status in real_cases:
    chunks = retrieve(term)
    answer = explain_term(term, value, unit, ref_range, status, chunks)
    print(f"\n=== {term} ({status}) ===")
    print(answer)
    time.sleep(3)    # free tier ki speed limit se bachne ke liye

# --- Trap 1: term knowledge base mein hai hi nahi (retriever khaali dega) ---
chunks = retrieve("Banana smoothie")
print("\n=== TRAP 1: Banana smoothie ===")
print(explain_term("Banana smoothie", 5, "units", "1 - 2", "high", chunks))

# --- Trap 2: galat context. Zinc ka sawaal, par hum Hemoglobin ke chunks de rahe hain ---
wrong_chunks = retrieve("Hemoglobin")
print("\n=== TRAP 2: Zinc (galat sources) ===")
print(explain_term("Zinc", 50, "ug/dL", "70 - 120", "low", wrong_chunks))