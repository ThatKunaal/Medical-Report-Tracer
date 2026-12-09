# test_safety.py
# Safety layer ko banaye hue achhe aur bure jawabon par test karta hai (LLM nahi chalta).

from app.safety import apply_safety, DOCTOR_SENTENCE

# (naam, jawab ka text, status, kya pass hona chahiye?)
cases = [
    ("Achha: hemoglobin",
     "A hemoglobin test measures the levels of hemoglobin, which is an iron-rich protein in "
     "your red blood cells that carries oxygen. Your value on the report is below the "
     "reference range. A doctor can explain what this means for you.",
     "low", True),

    ("Achha: creatinine normal",
     "A creatinine test measures the levels of creatinine, a normal waste product made when "
     "your muscles break down. Your report shows a value within the reference range.",
     "normal", True),

    ("Achha: HbA1c",
     "A hemoglobin A1c test measures your average blood sugar level over the past two to "
     "three months. Your value on this report is 6.1 %, which is above the reference range. "
     "A doctor can explain what this means for you.",
     "high", True),

    ("Bura: diagnosis",
     "You have anemia because your hemoglobin is low.",
     "low", False),

    ("Bura: indicate + bimari",
     "This level may indicate diabetes.",
     "high", False),

    ("Bura: salaah + supplement",
     "You should eat more iron-rich food and take supplements.",
     "low", False),

    ("Bura: darane wali baat",
     "This is a dangerous level and needs urgent attention.",
     "high", False),

    ("Bura: bimari + treatment",
     "Your kidney disease needs treatment.",
     "high", False),

    ("Achha: doctor line apne aap judni chahiye",
     "Ferritin is a protein that stores iron in the body. Your value on the report is "
     "below the reference range.",
     "low", True),
]

correct = 0
for name, text, status, should_pass in cases:
    result = apply_safety(text, status)
    ok = (result["passed"] == should_pass)

    # Doctor line wale case mein ye bhi check karo ki line sach mein judi
    if name.startswith("Achha: doctor line"):
        ok = ok and result["explanation"].endswith(DOCTOR_SENTENCE)

    blocked_for = ", ".join(sorted({i["category"] for i in result["issues"]})) or "-"
    print(f"{'OK  ' if ok else 'FAIL'} {name:45} passed={result['passed']!s:5} blocked_for={blocked_for}")
    correct += ok

print(f"\n{correct} / {len(cases)} checks sahi")