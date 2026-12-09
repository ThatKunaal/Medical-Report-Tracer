# parser.py
# Kaam: lab report (text ya PDF) se har test ki 4 cheezein nikalna:
#       test name, value, unit, reference range
# Phir value ko range se compare karke status dena: low / normal / high.

import re
from pathlib import Path

import pdfplumber

# --- Regex ke chhote tukde ---
NUMBER = r"\d+(?:\.\d+)?"      # 118 ya 6.1 jaisa number
DASH = "[-\u2013]"             # normal dash (-) ya lamba dash (–), dono chalenge

# Ek test ki line ka pattern:
#   NAME   VALUE   UNIT   RANGE
# \s+ ka matlab "ek ya zyada spaces", isliye text report (zyada spaces)
# aur PDF (kam spaces) dono ek hi pattern se parse ho jaate hain.
LINE_PATTERN = re.compile(
    rf"^(?P<name>[A-Za-z][A-Za-z0-9 ()/.\-]*?)\s+"      # test ka naam
    rf"(?P<value>{NUMBER})\s+"                          # value
    rf"(?P<unit>\S+)\s+"                                # unit (g/dL, %, ...)
    rf"(?P<range>{NUMBER}\s*{DASH}\s*{NUMBER}"          # range: 12.0 - 15.5
    rf"|[<>]=?\s*{NUMBER})\s*$"                         # ya: < 5.7, > 40
)


def get_status(value, range_text):
    """
    Value ko reference range se compare karta hai.
    Return: "low", "normal", "high" (ya "unknown" agar range samajh na aaye).
    """
    # Case 1: dono limits wali range, jaise "12.0 - 15.5"
    match = re.fullmatch(rf"({NUMBER})\s*{DASH}\s*({NUMBER})", range_text)
    if match:
        low, high = float(match.group(1)), float(match.group(2))
        if value < low:
            return "low"
        if value > high:
            return "high"
        return "normal"

    # Case 2: ek limit wali range, jaise "< 5.7" ya "> 40"
    match = re.fullmatch(rf"([<>]=?)\s*({NUMBER})", range_text)
    if match:
        sign, limit = match.group(1), float(match.group(2))
        if sign == "<":
            return "normal" if value < limit else "high"
        if sign == "<=":
            return "normal" if value <= limit else "high"
        if sign == ">":
            return "normal" if value > limit else "low"
        return "normal" if value >= limit else "low"     # ">="

    return "unknown"


def parse_report_text(text):
    """
    Report ke poore text se tests ki list banata hai.
    Har test ek dictionary hota hai.
    """
    results = []

    for line in text.splitlines():
        line = line.strip()
        match = LINE_PATTERN.match(line)
        if not match:
            continue          # header, section title, separator wagairah ko chhod do

        value = float(match.group("value"))
        range_text = re.sub(r"\s+", " ", match.group("range")).strip()

        results.append({
            "test_name": match.group("name").strip(),
            "value": value,
            "unit": match.group("unit"),
            "reference_range": range_text,
            "status": get_status(value, range_text),
        })

    return results


def extract_pdf_text(file):
    """
    PDF se text nikalta hai (pdfplumber se).
    'file' ek path ho sakta hai ya file-jaisa object (API upload ke liye, Step 11).
    """
    pages = []
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            pages.append(page.extract_text() or "")
    return "\n".join(pages)


def parse_report(path):
    """File ka type dekh ke (.txt ya .pdf) sahi tareeke se parse karta hai."""
    path = Path(path)
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        text = extract_pdf_text(path)
    elif suffix == ".txt":
        text = path.read_text(encoding="utf-8")
    else:
        raise ValueError(f"Ye file type support nahi hai: {suffix}")

    return parse_report_text(text)