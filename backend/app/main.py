# main.py
# Kaam: FastAPI server. Do endpoints:
#   GET  /health  -> server theek hai ya nahi
#   POST /analyze -> lab report (PDF/TXT) upload karo, explanations ka JSON pao

import io
import traceback
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.config import DISCLAIMER, GEMINI_API_KEY, GEMINI_MODEL
from app.parser import extract_pdf_text, parse_report_text
from app.pipeline import analyze_text

# --- Limits (galat ya bahut badi files se bachne ke liye) ---
MAX_FILE_BYTES = 5 * 1024 * 1024    # 5 MB
MAX_TESTS = 40                      # ek report mein max itne tests
ALLOWED_TYPES = {".pdf", ".txt"}

# --- CORS: kin frontend addresses (origins) ko API call karne ki permission hai ---
ALLOWED_ORIGINS = [
    "http://localhost:5173",    # Vite dev server (npm run dev)
    "http://127.0.0.1:5173",
    "http://localhost:4173",    # Vite preview (npm run preview)
    "http://127.0.0.1:4173",
]

state = {"index_ready": False}      # kya FAISS index load ho gaya?


@asynccontextmanager
async def lifespan(app):
    """Server shuru hote hi model + index load kar leta hai (pehli request slow na ho)."""
    try:
        from app.retriever import _load_once
        _load_once()
        state["index_ready"] = True
        print("Index aur model load ho gaye. Server ready.")
    except Exception as error:
        print(f"WARNING: index load nahi hua: {error}")
        print("Pehle 'python -m app.embed_index' chalao.")
    yield


app = FastAPI(
    title="Medical Report Analyzer API",
    description="Lab report ke terms ko simple language mein samjhata hai. "
                "Sirf educational. Diagnosis ya treatment nahi.",
    version="1.0",
    lifespan=lifespan,
)

# CORS middleware: browser ke preflight (OPTIONS) request ko jawab deta hai
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    """Server aur zaroori cheezein theek hain ya nahi."""
    return {
        "status": "ok" if state["index_ready"] else "index_not_loaded",
        "index_loaded": state["index_ready"],
        "llm_model": GEMINI_MODEL,
        "gemini_key_configured": bool(GEMINI_API_KEY) and not GEMINI_API_KEY.startswith("yahan_"),
        "disclaimer": DISCLAIMER,
    }


# Note: ye 'def' hai, 'async def' nahi. Pipeline mein LLM calls wait karti hain (blocking).
# 'def' hone par FastAPI use alag thread mein chalata hai, to baaki requests (jaise /health) nahi atakti.
@app.post("/analyze")
def analyze(file: UploadFile = File(...)):
    """Lab report upload karo (.pdf ya .txt). Har test ka explanation JSON mein milega."""
    filename = file.filename or "report"
    suffix = Path(filename).suffix.lower()

    # 1) File type check
    if suffix not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Sirf .pdf ya .txt report upload karo.",
        )

    # 2) Server ready hai?
    if not state["index_ready"]:
        raise HTTPException(
            status_code=503,
            detail="Knowledge base index load nahi hua. Admin ko 'python -m app.embed_index' chalana hoga.",
        )

    # 3) File padho (size limit ke saath)
    data = file.file.read(MAX_FILE_BYTES + 1)
    if not data:
        raise HTTPException(status_code=400, detail="File khaali hai.")
    if len(data) > MAX_FILE_BYTES:
        raise HTTPException(status_code=413, detail="File 5 MB se badi hai.")

    # 4) File se text nikalo
    try:
        if suffix == ".pdf":
            text = extract_pdf_text(io.BytesIO(data))
        else:
            text = data.decode("utf-8", errors="replace")
    except Exception:
        raise HTTPException(
            status_code=422,
            detail="File padhi nahi ja saki. PDF kharab ho sakti hai.",
        )

    # 5) Tests nikalo, aur check karo ki kuch mila ya nahi
    tests = parse_report_text(text)
    if not tests:
        raise HTTPException(
            status_code=422,
            detail="Report mein koi test nahi mila. Report text-based honi chahiye "
                   "(scanned photo wali PDF abhi support nahi hoti).",
        )
    if len(tests) > MAX_TESTS:
        raise HTTPException(
            status_code=422,
            detail=f"Report mein {len(tests)} tests hain. Ek baar mein max {MAX_TESTS} allowed hain.",
        )

    # 6) Asli kaam: pipeline chalao
    try:
        results = analyze_text(text)
    except Exception:
        traceback.print_exc()          # asli error server ke terminal mein dikhega
        raise HTTPException(
            status_code=500,
            detail="Analysis ke dauran dikkat aayi. Thodi der baad dobara try karo.",
        )

    # 7) Summary banao
    summary = {"low": 0, "normal": 0, "high": 0, "unknown": 0}
    for item in results:
        summary[item["status"]] = summary.get(item["status"], 0) + 1

    return {
        "filename": filename,
        "total_tests": len(results),
        "summary": summary,
        "results": results,
        "disclaimer": DISCLAIMER,
    }