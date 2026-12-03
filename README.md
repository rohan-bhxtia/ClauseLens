<div align="center">

# 🔍 ClauseLens

### Know what you're signing before you sign it.

Upload an Indian rental agreement. Get the key terms, the **exact sentence and page** behind each one,<br>
the clauses worth a closer look, and answers to your own questions.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-20232A?logo=react&logoColor=61DAFB)
![Vite](https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white)
![Gemini](https://img.shields.io/badge/Google-Gemini-4285F4?logo=googlegemini&logoColor=white)

[Demo](#-demo) · [Run it](#-run-it) · [How it works](#-how-it-works) · [Results](#-results) · [API](#-api) · [Limits](#-known-limits)

</div>

> [!NOTE]
> ClauseLens is informational only. It is not legal advice.

## 🎬 Demo

<!-- DEMO VIDEO: edit this file on github.com, drag the .mp4 here, and replace the line below with the link GitHub creates. -->

_Demo video coming soon._

## ✨ What it does

| | |
|---|---|
| 📄 **Reads the lease** | Extracts 15 key terms: rent, deposit, lock-in, notice periods, rent increase, late fee and more |
| 🔎 **Shows its source** | Displays the quoted sentence and page number behind each term it finds |
| ✅ **Checks the AI** | Looks up every quote in the PDF text, so an invented quote gets caught |
| 🚩 **Flags risks** | Uses fixed Python rules, not AI opinion, so the same terms always give the same flags |
| 🙋 **Admits doubt** | Marks unclear or unverified terms as "Needs review" |
| 💬 **Answers questions** | Cites the lease, or declines when it can't find the answer there |

## 🚀 Run it

**You need:**

- [uv](https://docs.astral.sh/uv/getting-started/installation/), which also installs Python 3.12 if you don't have it
- [Node.js](https://nodejs.org/) 20.19+ or 22.12+
- A [Gemini API key](https://aistudio.google.com/apikey)

### 1. Set up (once)

```bash
git clone https://github.com/rohan-bhxtia/ClauseLens.git
cd ClauseLens

# Add your Gemini key
echo "GEMINI_API_KEY=your_key_here" > .env

# Install the backend and the web app
uv sync
npm install --prefix frontend
```

### 2. Start the API (terminal 1)

```bash
uv run uvicorn clauselens.api.main:app --reload
```

### 3. Start the web app (terminal 2)

```bash
npm run dev --prefix frontend
```

### 4. Try it

Open **http://localhost:5173** and upload one of the sample leases, such as `data/lease_02.pdf`.

The first analysis is the slowest, because the PDF-reading models are downloaded on first use.
Press `Ctrl+C` in each terminal to stop.

<details>
<summary><b>Something not working?</b></summary>

| Problem | Fix |
|---|---|
| The page says "API offline" | Start the API (step 2), and open `localhost:5173`, not `127.0.0.1:5173` |
| `gemini_api_key` "Field required" error | Create `.env` in the project root and start the API from there |
| Port 8000 or 5173 is already in use | Find what is using it with `lsof -i :8000` or `lsof -i :5173`, then stop it |
| Server error during analysis | Gemini may be busy or your free-tier limit reached. Wait a minute and try again |

</details>

<details>
<summary><b>Use it from the terminal instead</b></summary>

```bash
# Ask a question about a sample lease
uv run python scripts/try_qa.py lease_01 "Can the landlord terminate early?"

# Extract a single term
uv run python scripts/try_extract.py lease_01 monthly_rent
```

</details>

## 🧠 How it works

```mermaid
flowchart LR
    PDF([Lease PDF]) --> Parse[Read pages<br/>Docling]
    Parse --> Split[Split into<br/>clauses]
    Split --> Type{Residential<br/>lease?}
    Type -- no --> Stop([Stop and<br/>explain why])
    Type -- yes --> Find[Find relevant<br/>clauses]
    Find --> Extract[Extract 15 terms<br/>Gemini + Pydantic]
    Extract --> Verify[Check each quote<br/>against the PDF]
    Verify --> Rules[Risk rules]
    Verify --> Review[Needs review]
    Rules --> UI([Web app])
    Review --> UI
```

Questions take a similar path: find the relevant clauses, answer with citations or decline, then check every quoted sentence against the PDF.

Gemini calls retry on temporary failures, switch to a backup model if needed, and are cached so identical requests aren't repeated.

### Risk rules

| Flag | Raised when | Severity |
|---|---|---|
| High deposit | Deposit is more than 3× the monthly rent | 🔴 High |
| Long lock-in | Lock-in is longer than 180 days | 🟠 Medium |
| Notice imbalance | Tenant must give more notice than the landlord | 🟠 Medium |
| Steep rent increase | Increase is above 10% | 🟠 Medium |
| Missing refund time | No clear deadline for returning the deposit | 🟠 Medium |
| Landlord early termination | Landlord can end the lease early | 🟡 Low |

These thresholds are sensible defaults chosen by hand, not legal limits.

## 📊 Results

Measured against 75 hand-checked answers: 15 questions on each of 5 leases.

| What was measured | Result |
|---|---|
| Correct status (found / not stated / unclear) | **94.67%** (71/75) |
| Correct answer, when the lease states one | **96.30%** (52/54) |
| Quotes found on the cited page | **100%** (57/57) |
| Right clause in the top 3 search results | **100%** (55/55) |

> [!IMPORTANT]
> These are early numbers, not general accuracy. All 5 leases are synthetic and cleanly formatted.
> The tests used embedding search, while the web app currently uses simpler TF-IDF search, which
> found the right clause in the top 3 for 83.6% of the same questions. Live results may be lower.

<details>
<summary><b>Reproduce the numbers</b></summary>

```bash
uv run python eval/run_retrieval.py      # clause search
uv run python eval/score_extraction.py   # score the saved extraction run, no API calls
uv run python eval/run_extraction.py     # redo the extraction with Gemini; overwrites the saved run
```

</details>

## 🔌 API

With the API running, interactive docs are at **http://127.0.0.1:8000/docs**.

| Endpoint | What it does |
|---|---|
| `GET /health` | Check the API is running |
| `POST /documents` | Upload a PDF (up to 10 MB) |
| `POST /documents/{id}/analyze` | Run the full analysis |
| `GET /documents/{id}/analysis` | Get the latest saved analysis |
| `POST /documents/{id}/ask` | Ask a question about the lease |

```bash
# Upload a lease; returns {"document_id": "..."}
curl -F "file=@data/lease_02.pdf" http://127.0.0.1:8000/documents

# Ask about it, using the id you got back
curl -X POST http://127.0.0.1:8000/documents/DOCUMENT_ID/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Who pays for repairs?"}'
```

## 🧪 Tests

```bash
uv run pytest                  # backend: 140 tests
npm test --prefix frontend     # web app: 9 tests
```

## 🗂️ Project layout

```text
src/clauselens/
├── ingest/       PDF → text → clauses
├── classify/     is this a residential lease?
├── retrieval/    find the relevant clauses
├── extraction/   extract terms and verify quotes
├── risk/         risk rules and review list
├── qa/           answers with citations
├── llm/          Gemini retries, backup model, cache
├── storage/      SQLite
├── api/          FastAPI endpoints
└── pipeline.py   connects the steps
frontend/         React web app
eval/             hand-checked answers and scoring
data/             5 synthetic sample leases
tests/            backend tests
```

## ⚠️ Known limits

- **Privacy:** lease text is sent to Google's Gemini API, and uploads are stored unencrypted on your machine. Personal details are not hidden yet, so use a sample lease or remove them first.
- **Local use only:** there is no login, so don't put it on the public internet as it is.
- **A verified quote is not a verified answer:** the check proves the sentence is in the PDF, not that it fully supports the answer.
- **Questions can be missed:** it may decline a question the lease does answer, and Q&A accuracy has not been measured yet.

## 🛣️ Not built (out of scope for this version)

- [ ] One-command accuracy report
- [ ] Safety tests
- [ ] Personal-data protection
- [ ] Demo video
- [ ] Compare two leases

The full build log, including mistakes and decisions, is in [PROGRESS.md](PROGRESS.md).
