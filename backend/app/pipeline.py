# pipeline.py
# Kaam: parser + retriever + LLM ko jodna.
# Input : lab report (text ya PDF)
# Output: har test ke liye ek dictionary (JSON jaisa):
#         term, value, unit, reference_range, status, explanation, citation_url, citations

from app.safety import apply_safety
from app.config import DISCLAIMER
import re
import time

from app.parser import parse_report, parse_report_text
from app.retriever import retrieve
from app.llm import explain_term
from app.prompts import NOT_FOUND_TEXT

PAUSE_BETWEEN_TESTS = 2    # free tier ki speed limit se bachne ke liye (seconds)

# LLM jawab mein [1], [2], [1, 3] jaise citations likhta hai. Unhe pakadne ka pattern.
CITATION_PATTERN = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")
# Display ke liye text se ye brackets hatane ka pattern
CITATION_REMOVE = re.compile(r"\s*\[\d+(?:\s*,\s*\d+)*\]")


def extract_citation_urls(answer, chunks):
    """
    LLM ke jawab mein [1], [2] dhundta hai aur unhe asli source URLs mein badalta hai.
    Number 1 ka matlab chunks ki list ka pehla chunk, 2 ka matlab doosra, wagairah.
    """
    urls = []
    for group in CITATION_PATTERN.findall(answer):
        for number in group.split(","):
            position = int(number) - 1
            if 0 <= position < len(chunks):
                url = chunks[position]["source_url"]
                if url not in urls:          # same URL dobara nahi
                    urls.append(url)
    return urls


def clean_explanation(answer):
    """Explanation se [1] jaise brackets hata deta hai (citation alag field mein jaata hai)."""
    return CITATION_REMOVE.sub("", answer).strip()


def is_not_found(answer):
    """Kya LLM ne 'Not found in sources.' bola?"""
    return answer.strip().rstrip(".").lower() == NOT_FOUND_TEXT.rstrip(".").lower()


def _explain_with_retry(test, chunks):
    """LLM ko bulata hai. Fail ho to 10 second baad ek baar aur try karta hai."""
    for attempt in (1, 2):
        try:
            return explain_term(
                test["test_name"], test["value"], test["unit"],
                test["reference_range"], test["status"], chunks,
            )
        except RuntimeError as error:
            if attempt == 2:
                raise
            print(f"   LLM error, 10 sec baad dobara try: {str(error)[:120]}")
            time.sleep(10)


GENERATION_FAILED_TEXT = "Explanation could not be generated right now. Please try again."


def analyze_one(test):
    """Ek test (parser ka dictionary) ko poora process karta hai."""
    # Step A: knowledge base se relevant chunks lao
    chunks = retrieve(test["test_name"])

    # Step B: LLM se explanation lo
    raw_answer = None
    if not chunks:
        raw_answer = NOT_FOUND_TEXT            # kuch mila hi nahi, LLM ki zaroorat nahi
    else:
        try:
            raw_answer = _explain_with_retry(test, chunks)
        except RuntimeError:
            raw_answer = None                  # LLM chali hi nahi

    # Step C: jawab ko final shape do
    is_real_answer = False                     # kya ye LLM ka asli explanation hai?
    if raw_answer is None:
        explanation = GENERATION_FAILED_TEXT
        citations = []
    elif is_not_found(raw_answer):
        explanation = NOT_FOUND_TEXT
        citations = []
    else:
        citations = extract_citation_urls(raw_answer, chunks)
        if not citations:
            citations = [chunks[0]["source_url"]]   # LLM [n] likhna bhool gaya
        explanation = clean_explanation(raw_answer)
        is_real_answer = True

    # Step D: SAFETY LAYER (naya)
    safety = apply_safety(explanation, test["status"], is_real_answer)
    if not safety["passed"]:
        for issue in safety["issues"]:
            print(f"   SAFETY BLOCK ({test['test_name']}): "
                  f"{issue['category']} -> '{issue['matched']}'")
        citations = []                         # block hua jawab, to citation bhi nahi

    return {
        "term": test["test_name"],
        "value": test["value"],
        "unit": test["unit"],
        "reference_range": test["reference_range"],
        "status": test["status"],
        "explanation": safety["explanation"],
        "citation_url": citations[0] if citations else None,   # mukhya citation
        "citations": citations,                                # saari citations
        "safety_passed": safety["passed"],
        "safety_issues": sorted({i["category"] for i in safety["issues"]}),
        "disclaimer": DISCLAIMER,              # har result ke saath
    }


def _analyze_tests(tests, verbose=False):
    results = []
    for number, test in enumerate(tests, start=1):
        if verbose:
            print(f"[{number}/{len(tests)}] {test['test_name']} ...")
        results.append(analyze_one(test))
        if number < len(tests):
            time.sleep(PAUSE_BETWEEN_TESTS)
    return results


def analyze_text(text, verbose=False):
    """Report ke text se poora analysis (API mein upload ke baad ye use hoga)."""
    return _analyze_tests(parse_report_text(text), verbose)


def analyze_file(path, verbose=False):
    """Report file (.txt ya .pdf) se poora analysis."""
    return _analyze_tests(parse_report(path), verbose)