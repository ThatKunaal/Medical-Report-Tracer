# test_api.py
# Chal rahe server (http://127.0.0.1:8000) ko test karta hai:
#   - /health
#   - 3 sample reports (mix of pdf aur txt)
#   - galat inputs (error handling)
#   - har jawab par safety audit

import requests

from app.config import SAMPLE_REPORTS_DIR, DISCLAIMER
from app.safety import check_text, DOCTOR_SENTENCE

BASE = "http://127.0.0.1:8000"
TIMEOUT = 300          # LLM wali requests slow hoti hain

passed = 0
failed = 0


def check(name, condition, detail=""):
    """Ek check ka PASS/FAIL print karta hai."""
    global passed, failed
    if condition:
        passed += 1
        print(f"  PASS  {name}")
    else:
        failed += 1
        print(f"  FAIL  {name}  {detail}")


def post_file(filename, content, content_type):
    return requests.post(
        f"{BASE}/analyze",
        files={"file": (filename, content, content_type)},
        timeout=TIMEOUT,
    )


# ---------------------------------------------------------------
print("\n[1] /health")
r = requests.get(f"{BASE}/health", timeout=30)
check("status code 200", r.status_code == 200)
body = r.json()
check("index_loaded true", body.get("index_loaded") is True)
check("gemini key configured", body.get("gemini_key_configured") is True)

# ---------------------------------------------------------------
# (file ka naam, kitne tests hone chahiye, content type)
reports = [
    ("sample_report_1.pdf", 6, "application/pdf"),
    ("sample_report_2.txt", 8, "text/plain"),
    ("sample_report_3.pdf", 10, "application/pdf"),
]

for filename, expected_tests, content_type in reports:
    print(f"\n[2] /analyze with {filename}  (thoda time lagega...)")
    content = (SAMPLE_REPORTS_DIR / filename).read_bytes()
    r = post_file(filename, content, content_type)

    check("status code 200", r.status_code == 200, f"(mila: {r.status_code} {r.text[:150]})")
    if r.status_code != 200:
        continue

    data = r.json()
    results = data["results"]
    check(f"total_tests == {expected_tests}", data["total_tests"] == expected_tests,
          f"(mila: {data['total_tests']})")
    check("top-level disclaimer sahi hai", data["disclaimer"] == DISCLAIMER)

    # --- Har result par safety audit ---
    keys_ok = all({"term", "value", "status", "explanation", "citation_url"} <= set(x) for x in results)
    check("har result mein zaroori keys hain", keys_ok)

    check("har result mein disclaimer hai", all(x["disclaimer"] == DISCLAIMER for x in results))

    # Safety patterns ko output par dobara chalao (alag se audit)
    flagged = [x["term"] for x in results if check_text(x["explanation"])]
    check("kisi explanation mein diagnosis/treatment jaisi phrase nahi", not flagged, f"(mila: {flagged})")

    # Range ke bahar wale (low/high) jawab doctor wali line se khatam hone chahiye
    missing_doctor = [
        x["term"] for x in results
        if x["status"] in ("low", "high") and x["safety_passed"]
        and DOCTOR_SENTENCE.lower() not in x["explanation"].lower()
        and x["explanation"] not in ("Not found in sources.",)
    ]
    check("low/high jawabon mein doctor wali line hai", not missing_doctor, f"(missing: {missing_doctor})")

    # Citation sirf MedlinePlus/WHO ki honi chahiye
    bad_cites = [
        x["term"] for x in results
        if x["citation_url"] and not x["citation_url"].startswith(
            ("https://medlineplus.gov/", "https://www.who.int/"))
    ]
    check("citations sirf MedlinePlus/WHO ki hain", not bad_cites, f"(galat: {bad_cites})")

    # LLM ki dikkat to nahi aayi?
    llm_failed = [x["term"] for x in results if x["explanation"].startswith("Explanation could not be generated")]
    check("kisi test par LLM fail nahi hui", not llm_failed, f"(fail: {llm_failed}; 1 minute ruk ke dobara chalao)")

    # Kitne block hue (ye galti nahi, sirf jaankari)
    blocked = [x["term"] for x in results if not x["safety_passed"]]
    print(f"  INFO  safety layer ne block kiye: {blocked or 'koi nahi'}")

# ---------------------------------------------------------------
print("\n[3] Galat inputs (error handling)")

r = post_file("bad.csv", b"a,b,c", "text/csv")
check("galat file type -> 400", r.status_code == 400, f"(mila: {r.status_code})")

r = post_file("empty.txt", b"", "text/plain")
check("khaali file -> 400", r.status_code == 400, f"(mila: {r.status_code})")

r = post_file("notests.txt", b"hello world, ye koi lab report nahi hai", "text/plain")
check("bina tests wali file -> 422", r.status_code == 422, f"(mila: {r.status_code})")

r = post_file("fake.pdf", b"this is not a real pdf", "application/pdf")
check("kharab PDF -> 422", r.status_code == 422, f"(mila: {r.status_code})")

# ---------------------------------------------------------------
print(f"\n=== Result: {passed} PASS, {failed} FAIL ===")