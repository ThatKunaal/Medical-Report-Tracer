# test_pipeline.py
# Poori pipeline ko ek sample report par chalata hai.

import json
import sys

from app.config import SAMPLE_REPORTS_DIR, DATA_DIR
from app.pipeline import analyze_file

# Windows console mein special characters print karne ke liye
sys.stdout.reconfigure(encoding="utf-8")

# Command ke saath file diye bina chalao to sample_report_1.pdf use hoga
path = sys.argv[1] if len(sys.argv) > 1 else SAMPLE_REPORTS_DIR / "sample_report_1.pdf"
print(f"Report: {path}\n")

results = analyze_file(path, verbose=True)

# Poora output file mein save karo
out_file = DATA_DIR / "pipeline_output.json"
out_file.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

# Pehle 2 results screen par dikhao
print("\n--- Pehle 2 results (JSON) ---")
print(json.dumps(results[:2], indent=2, ensure_ascii=False))

# Chhota summary
required = {"term", "value", "status", "explanation", "citation_url"}
all_keys_ok = all(required <= set(r) for r in results)
with_citation = sum(1 for r in results if r["citation_url"])
not_found = sum(1 for r in results if r["explanation"] == "Not found in sources.")

print("\n--- Summary ---")
print(f"Total tests        : {len(results)}")
print(f"Citation ke saath  : {with_citation}")
print(f"Not found in sources: {not_found}")
print(f"Saari keys maujood : {'OK' if all_keys_ok else 'MISSING'}")
print(f"Poora output saved : {out_file}")