<div align="center">

# 🧪 MEDLAB: Medical Report Analyzer (RAG)

**Lab report ke technical terms, simple language mein, trusted sources ke citation ke saath.**

![Python](https://img.shields.io/badge/Python-3.10--3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-646CFF?logo=vite&logoColor=white)
![FAISS](https://img.shields.io/badge/FAISS-vector%20search-0467DF)
![Gemini](https://img.shields.io/badge/Gemini%20API-4285F4?logo=google&logoColor=white)
![Status](https://img.shields.io/badge/data-synthetic%20only-success)

> ⚠️ **Educational only. Consult a doctor.** Ye tool kabhi diagnose nahi karta aur kabhi ilaaj ya dawai suggest nahi karta.

</div>

---

## 📌 Problem aur Solution

| | |
|---|---|
| **Problem** | Lab reports technical terms se bhari hoti hain, jo students aur families ko samajh nahi aate. |
| **Solution** | Ek **RAG** (Retrieval-Augmented Generation) tool: report upload karo, har test ka explanation milega, **MedlinePlus / WHO** ke source link ke saath. |
| **Rule** | Sirf terms explain karta hai. Diagnosis nahi, treatment nahi. |
| **Data** | Sirf **synthetic** sample reports. Real patient data kabhi nahi. |

---

## ✨ Features

- 📄 **PDF ya TXT** report upload (text-based)
- 🔍 Har test ka **name, value, unit, reference range** automatic parse
- 🚦 **LOW / NORMAL / HIGH** flag, report ki apni range se **code** nikalta hai (LLM nahi)
- 📚 **Semantic search** (FAISS) se knowledge base ke top 3 chunks
- 🤖 **Gemini** sirf retrieved sources se simple explanation likhta hai
- 🔗 Har explanation ke saath **citation URL**
- 🛡️ **4-layer safety**: diagnosis, treatment, darane wali baat aur bimari ke naam block
- 🌗 Dark / Light theme, responsive UI

---

## 🏗️ Architecture

```mermaid
flowchart LR
    U[👤 User] -->|PDF / TXT| F[⚛️ React Frontend<br/>Vercel]
    F -->|POST /analyze<br/>multipart/form-data| B[⚡ FastAPI Backend]
    B --> P[📑 Parser<br/>name, value, unit, range, status]
    P --> R[🔎 Retriever<br/>MiniLM + FAISS top 3]
    R --> L[🤖 Gemini<br/>sirf sources se explain]
    L --> S[🛡️ Safety Layer<br/>block + disclaimer]
    S -->|JSON + citation| F
    KB[(📚 MedlinePlus + WHO<br/>chunks)] --> R
```

**Flow:** Upload → Parse → Retrieve → Explain → Safety check → JSON + citation.

---

## 🛡️ Safety Design (Defense in Depth)

| Layer | Kaam |
|---|---|
| 1️⃣ Trusted sources | Knowledge base sirf MedlinePlus aur WHO pages se |
| 2️⃣ Source-only LLM | LLM ko sirf retrieved text use karna hai, warna `Not found in sources.` |
| 3️⃣ Strict system prompt | No diagnosis, no treatment, no disease names, no "dangerous/urgent" |
| 4️⃣ Code post-check | Regex check jo galti hone par jawab block karta hai, aur disclaimer har result mein lagata hai |

> Safety check keyword-based hai. Ye extra suraksha hai, medical guarantee nahi.

---

## 🧰 Tech Stack

| Part | Technology |
|---|---|
| Backend | Python, FastAPI, Uvicorn |
| Embeddings | `sentence-transformers` (`all-MiniLM-L6-v2`) |
| Vector store | FAISS (`faiss-cpu`) |
| LLM | Google Gemini API (`google-genai`) |
| Data collection | `requests`, `BeautifulSoup` |
| PDF reading | `pdfplumber` |
| Frontend | React 18, Vite, Tailwind CSS, Framer Motion, Recharts |
| Hosting | Frontend: Vercel · Backend: local + Cloudflare Tunnel |

---

## 📁 Project Structure

```text
medical-report-analyzer/
├── backend/
│   ├── app/
│   │   ├── config.py            # settings, paths, disclaimer
│   │   ├── collect_kb.py        # MedlinePlus / WHO pages download
│   │   ├── chunker.py           # 300-500 word chunks
│   │   ├── embed_index.py       # embeddings + FAISS index
│   │   ├── retriever.py         # term -> top 3 chunks + source URL
│   │   ├── parser.py            # report parser + low/normal/high
│   │   ├── prompts.py           # strict system prompt
│   │   ├── llm.py               # Gemini call
│   │   ├── safety.py            # post-check + disclaimer
│   │   ├── pipeline.py          # sab ko jodta hai
│   │   └── main.py              # FastAPI: /health, /analyze
│   ├── data/
│   │   ├── raw/                 # downloaded pages
│   │   ├── sample_reports/      # synthetic reports (txt + pdf)
│   │   └── chunks.json
│   ├── requirements.txt
│   └── test_*.py
└── frontend/                    # React + Vite app
```

---

## 🔌 API

### `GET /health`
Server aur index ka status.

### `POST /analyze`
`multipart/form-data`, field ka naam `file` (`.pdf` ya `.txt`, max 5 MB).

<details>
<summary><b>Response ka example (click karo)</b></summary>

```json
{
  "filename": "sample_report_2.pdf",
  "total_tests": 8,
  "summary": { "low": 1, "normal": 2, "high": 5, "unknown": 0 },
  "results": [
    {
      "term": "HbA1c",
      "value": 6.1,
      "unit": "%",
      "reference_range": "< 5.7",
      "status": "high",
      "explanation": "...",
      "citation_url": "https://medlineplus.gov/...",
      "safety_passed": true,
      "disclaimer": "Educational only, consult a doctor."
    }
  ],
  "disclaimer": "Educational only, consult a doctor."
}
```
</details>

| Status code | Matlab |
|---|---|
| `400` | Galat ya khaali file |
| `413` | File 5 MB se badi |
| `422` | File padhi nahi gayi ya koi test nahi mila |
| `503` | Index load nahi hua |
| `500` | Analysis ke dauran dikkat |

---

## 🚀 Pehli baar setup (ek baar)

<details>
<summary><b>Backend setup (click karo)</b></summary>

```bat
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

`backend/.env` banao (**GitHub par kabhi push mat karna**):

```text
GEMINI_API_KEY=apni_key_yahan
GEMINI_MODEL=gemini-3.5-flash-lite
```

Knowledge base aur index banao:

```bat
python -m app.collect_kb
python -m app.make_sample_reports
python -m app.chunker
python -m app.embed_index
```
</details>

<details>
<summary><b>Frontend setup (click karo)</b></summary>

```bat
cd frontend
npm install
npm run dev
```

Local frontend `http://localhost:5173` par khulta hai aur backend `http://127.0.0.1:8000` ko call karta hai.
</details>

---

## ▶️ App chalane ke 3 Steps (har baar)

> Frontend Vercel par hai, backend laptop par. **Cloudflare Tunnel** laptop ke backend ko internet par laata hai.

### Step 1: Server on karo (Terminal 1)

```bat
cd backend
venv\Scripts\activate
python -m uvicorn app.main:app --port 8000
```

`Server ready` dikhe tab aage badho. Terminal band mat karna.

### Step 2: Cloudflare Tunnel on karo (Terminal 2)

```bat
cd backend
.\cloudflared.exe tunnel --url http://localhost:8000
```

Jo URL mile (`https://kuch-naam.trycloudflare.com`) use copy karo. Test: URL ke aage `/health` lagake kholo, `"status":"ok"` aana chahiye.

### Step 3: Vercel mein naya URL daalo aur Redeploy karo

1. Vercel project, **Settings**, **Environment Variables**
2. `VITE_API_URL` = tunnel URL (bina last `/` ke), **Save**
3. **Deployments**, latest ke `...`, **Redeploy**

Ready hone ke baad Vercel link kholo aur `sample_report_2.pdf` se test karo.

> Tunnel har baar naya URL deta hai, isliye Step 3 har baar karna padta hai.

---

## 🧪 Testing

Server chalte hue, doosre terminal mein:

```bat
python test_safety.py     :: safety layer (LLM nahi chalta)
python test_api.py        :: poori API + safety audit
```

---

## ⚠️ Known Limitations

- Scanned (image-only) PDFs support nahi hain
- Safety check keyword-based hai (extra layer, medical guarantee nahi)
- Reference range report se hi aati hai
- Explanations abhi sirf English mein hain
- Gemini free tier ki rate limits hain, to lambi report mein time lagta hai
- Backend laptop par chalta hai, to demo ke time laptop on rakhna padta hai

---

## 🔐 Security Notes

- `.env` aur API keys kabhi commit mat karo
- `cloudflared.exe` ko `.gitignore` mein rakho
- Sirf synthetic data use karo, kabhi real patient record upload mat karo

---

<div align="center">

**Educational only, consult a doctor.** 🩺

Made with ❤️ by [Kunal](https://github.com/ThatKunaal)

</div>
