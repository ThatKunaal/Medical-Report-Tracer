# test_parser.py
# 3 reports ko text aur PDF dono se parse karta hai aur results check karta hai.

from app.config import SAMPLE_REPORTS_DIR
from app.parser import parse_report

total = 0

for number in (1, 2, 3):
    txt_results = parse_report(SAMPLE_REPORTS_DIR / f"sample_report_{number}.txt")
    pdf_results = parse_report(SAMPLE_REPORTS_DIR / f"sample_report_{number}.pdf")

    print(f"\n=== sample_report_{number} : {len(txt_results)} tests ===")
    for r in txt_results:
        print(f"{r['test_name']:20} {r['value']:>7} {r['unit']:9} "
              f"{r['reference_range']:14} {r['status'].upper()}")

    # Text aur PDF ke results bilkul same hone chahiye
    same = txt_results == pdf_results
    print("txt aur pdf ke results same hain:", "OK" if same else "MISMATCH")
    total += len(txt_results)

print(f"\nTotal tests parsed: {total}")