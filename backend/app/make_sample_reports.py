# make_sample_reports.py
# Kaam: 3 SYNTHETIC (nakli) lab reports banana, text aur PDF dono formats mein.
# Isme koi real patient ka data nahi hai.
#
# Note: Hamare fixed tech stack mein PDF banane wali library nahi hai,
# isliye PDF ek simple plain-Python function se bana rahe hain
# (PDF ek simple text-based format hai, bas thoda sa structure chahiye).

from app.config import SAMPLE_REPORTS_DIR

# ---------------------------------------------------------------
# Reports ka data
# Har test: (test ka naam, value, unit, reference range)
# Dhyan: reports mein hum "H/L" flag nahi likh rahe,
# kyunki low/normal/high hum khud Step 7 mein nikalenge.
# ---------------------------------------------------------------
REPORTS = [
    {
        "lab_name": "SAMPLE DIAGNOSTICS LAB",
        "patient": "Sample Patient A",
        "age_sex": "29 / Female",
        "date": "2026-01-10",
        "sections": [
            ("COMPLETE BLOOD COUNT", [
                ("Hemoglobin",   "9.8",   "g/dL",     "12.0 - 15.5"),
                ("RBC Count",    "3.7",   "10^6/uL",  "4.0 - 5.2"),
                ("Hematocrit",   "30.1",  "%",        "36.0 - 46.0"),
                ("WBC Count",    "7.2",   "10^3/uL",  "4.0 - 11.0"),
                ("Platelets",    "265",   "10^3/uL",  "150 - 400"),
            ]),
            ("IRON STUDIES", [
                ("Ferritin",     "8",     "ng/mL",    "15 - 150"),
            ]),
        ],
    },
    {
        "lab_name": "SAMPLE DIAGNOSTICS LAB",
        "patient": "Sample Patient B",
        "age_sex": "45 / Male",
        "date": "2026-02-05",
        "sections": [
            ("DIABETES PROFILE", [
                ("Fasting Glucose", "118", "mg/dL",   "70 - 99"),
                ("HbA1c",           "6.1", "%",       "< 5.7"),
            ]),
            ("KIDNEY PROFILE", [
                ("Creatinine",      "0.9", "mg/dL",   "0.7 - 1.3"),
                ("Urea",            "14",  "mg/dL",   "7 - 20"),
            ]),
            ("LIPID PROFILE", [
                ("Total Cholesterol", "224", "mg/dL", "< 200"),
                ("Triglycerides",     "180", "mg/dL", "< 150"),
                ("HDL Cholesterol",   "38",  "mg/dL", "> 40"),
                ("LDL Cholesterol",   "142", "mg/dL", "< 100"),
            ]),
        ],
    },
    {
        "lab_name": "SAMPLE DIAGNOSTICS LAB",
        "patient": "Sample Patient C",
        "age_sex": "38 / Female",
        "date": "2026-03-18",
        "sections": [
            ("THYROID PROFILE", [
                ("TSH",           "6.8",  "uIU/mL",  "0.4 - 4.0"),
            ]),
            ("LIVER PROFILE", [
                ("ALT (SGPT)",    "62",   "U/L",     "7 - 56"),
                ("AST (SGOT)",    "38",   "U/L",     "10 - 40"),
                ("Bilirubin Total", "0.8", "mg/dL",  "0.1 - 1.2"),
                ("Albumin",       "4.2",  "g/dL",    "3.5 - 5.0"),
            ]),
            ("ELECTROLYTES AND OTHERS", [
                ("Sodium",        "139",  "mmol/L",  "135 - 145"),
                ("Potassium",     "4.4",  "mmol/L",  "3.5 - 5.0"),
                ("Calcium",       "9.4",  "mg/dL",   "8.6 - 10.2"),
                ("Vitamin D",     "18",   "ng/mL",   "30 - 100"),
                ("CRP",           "2.1",  "mg/L",    "< 3.0"),
            ]),
        ],
    },
]


def build_report_lines(report):
    """Ek report ke dictionary se text ki lines ki list banata hai."""
    lines = []
    lines.append(report["lab_name"])
    lines.append("*** SYNTHETIC SAMPLE REPORT - NOT A REAL PATIENT ***")
    lines.append("")
    lines.append(f"Patient Name : {report['patient']}")
    lines.append(f"Age / Sex    : {report['age_sex']}")
    lines.append(f"Report Date  : {report['date']}")
    lines.append("-" * 70)
    # Columns ko seedhi line mein rakhne ke liye fixed width (<26, <10, <12)
    lines.append(f"{'TEST NAME':<26}{'RESULT':<10}{'UNIT':<12}REFERENCE RANGE")
    lines.append("-" * 70)

    for section_title, tests in report["sections"]:
        lines.append("")
        lines.append(section_title)
        for name, value, unit, ref_range in tests:
            lines.append(f"{name:<26}{value:<10}{unit:<12}{ref_range}")

    lines.append("")
    lines.append("-" * 70)
    lines.append("End of report")
    return lines


def escape_pdf_text(text):
    """PDF mein ( ) aur \\ special hote hain, unhe escape karna padta hai."""
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def write_simple_pdf(lines, path):
    """Plain Python se ek simple 1-page PDF banata hai (Courier font mein)."""
    if len(lines) > 55:
        raise ValueError("Report ek page mein nahi aayegi, lines kam karo.")

    # Page ke andar text likhne ke commands
    commands = [
        "BT",              # text shuru
        "/F1 9 Tf",        # font F1, size 9
        "13 TL",           # line ke beech ka gap
        "50 800 Td",       # page par shuru karne ki jagah (left, top)
    ]
    for line in lines:
        commands.append(f"({escape_pdf_text(line)}) Tj T*")   # likho, phir agli line
    commands.append("ET")  # text khatam
    stream = "\n".join(commands)

    # PDF ke 5 objects
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
        "/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        f"<< /Length {len(stream)} >>\nstream\n{stream}\nendstream",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>",
    ]

    # Objects ko jodo aur har object ki position (offset) yaad rakho
    pdf = "%PDF-1.4\n"
    offsets = []
    for number, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf += f"{number} 0 obj\n{obj}\nendobj\n"

    # Cross-reference table: PDF reader ko batata hai ki object kahan hai
    xref_position = len(pdf)
    pdf += f"xref\n0 {len(objects) + 1}\n"
    pdf += "0000000000 65535 f \n"
    for offset in offsets:
        pdf += f"{offset:010d} 00000 n \n"
    pdf += (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref_position}\n%%EOF\n"
    )

    path.write_bytes(pdf.encode("latin-1"))


def main():
    SAMPLE_REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    for number, report in enumerate(REPORTS, start=1):
        lines = build_report_lines(report)

        # 1) Text file
        txt_path = SAMPLE_REPORTS_DIR / f"sample_report_{number}.txt"
        txt_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

        # 2) PDF file
        pdf_path = SAMPLE_REPORTS_DIR / f"sample_report_{number}.pdf"
        write_simple_pdf(lines, pdf_path)

        print(f"Bani: {txt_path.name} aur {pdf_path.name}")


if __name__ == "__main__":
    main()