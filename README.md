<div align="center">

<img src="docs/banner.svg" alt="ClauseLens: know what you're signing before you sign it" width="100%">

<br><br>

Upload an Indian rental agreement. Get the key terms, the **exact sentence and page** behind each one,<br>
the clauses worth a closer look, and answers to your own questions.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Gemini](https://img.shields.io/badge/Google-Gemini-4285F4?style=for-the-badge&logo=googlegemini&logoColor=white)

**[🎬 Demo](#-demo)** &nbsp;•&nbsp; **[✨ Features](#-what-it-does)** &nbsp;•&nbsp; **[🧠 Architecture](#-architecture)** &nbsp;•&nbsp; **[🚀 Run it](#-run-it)** &nbsp;•&nbsp; **[📊 Results](#-results)** &nbsp;•&nbsp; **[⚠️ Limits](#-known-limits)**

</div>

> [!NOTE]
> Informational only. Not legal advice.

---

## 🎬 Demo

<div align="center">

**Upload a lease → review the terms and their sources → check risk flags → ask a question**

</div>

https://github.com/user-attachments/assets/610fb170-4b1f-4887-b3a5-b369a0cc63c0

---

## ✨ What it does

<table>
<tr>
<td width="33%" valign="top"><h3>📄 Reads the lease</h3>Pulls out 15 key terms: rent, deposit, lock-in, notice, rent increase, late fee and more.</td>
<td width="33%" valign="top"><h3>🔎 Shows its source</h3>Every term comes with the quoted sentence and its page.</td>
<td width="33%" valign="top"><h3>✅ Checks the AI</h3>Each quote is looked up in the PDF, so an invented quote gets caught.</td>
</tr>
<tr>
<td valign="top"><h3>🚩 Flags risks</h3>Fixed Python rules decide, not AI opinion. Same terms, same flags.</td>
<td valign="top"><h3>💬 Answers questions</h3>Cites the lease, or says so when the answer isn't there.</td>
<td valign="top"><h3>📝 Lists what to review</h3>A needs-review list shows what to double-check.</td>
</tr>
</table>

---

## 🧠 Architecture

```mermaid
flowchart TB
    UI["🖥️ React web app"] <--> API["⚡ FastAPI"]

    subgraph ANALYZE["📑 Analyze a lease"]
        direction TB
        A["📄 Lease PDF"] --> B["Read and split into clauses<br/>Docling"]
        B --> C{"Residential lease?"}
        C -- No --> X["Stop and explain why"]
        C -- Yes --> D["Find relevant clauses"]
        D --> E["Extract 15 terms<br/>Gemini + Pydantic"]
        E --> F["Check every quote against the PDF"]
        F --> G["🚩 Risk rules"]
        F --> H["📝 Needs-review list"]
    end

    subgraph ASK["💬 Ask a question"]
        direction TB
        Q["Find relevant clauses"] --> R["Answer with citations"]
    end

    API --> A
    API --> Q
    G --> DB[("🗄️ SQLite")]
    H --> DB

    classDef ai fill:#dbeafe,stroke:#2563eb,color:#0f172a;
    classDef code fill:#dcfce7,stroke:#16a34a,color:#0f172a;
    class E,R ai;
    class B,D,F,G,H,Q code;
```

<div align="center">

🟦 AI step &nbsp;·&nbsp; 🟩 plain code

**The AI reads and answers. Code verifies the quotes and judges the risks.**

</div>

| Layer | Tools | Job |
|---|---|---|
| **Interface** | React | Upload, results and questions |
| **API** | FastAPI | Connects the web app to the pipeline |
| **Parsing** | Docling | PDF to text to clauses |
| **AI** | Gemini + Pydantic | Structured term extraction and answers |
| **Checks** | Plain Python | Quote verification and risk rules |
| **Storage** | SQLite | Saved analyses |

Gemini calls retry on temporary failures, switch to a backup model, and are cached.

<details>
<summary><b>🚩 Risk rules</b></summary>

| Flag | Raised when | Severity |
|---|---|---|
| High deposit | Deposit is more than 3× the monthly rent | 🔴 High |
| Long lock-in | Lock-in is longer than 180 days | 🟠 Medium |
| Notice imbalance | Tenant must give more notice than the landlord | 🟠 Medium |
| Steep rent increase | Increase is above 10% | 🟠 Medium |
| Missing refund time | No clear deadline for returning the deposit | 🟠 Medium |
| Landlord early termination | Landlord can end the lease early | 🟡 Low |

These thresholds are sensible defaults chosen by hand, not legal limits.

</details>

---

## 🚀 Run it

You need [Git](https://git-scm.com/downloads) and a [Gemini API key](https://aistudio.google.com/apikey).

### 1. Install tools (once)

**Windows (PowerShell)**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
winget install --id OpenJS.NodeJS.LTS -e --source winget
```

**macOS (Terminal)**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Mac users: also install Node.js **LTS** from [nodejs.org](https://nodejs.org/en/download).

Close the terminal and open a new one.

### 2. Download

```bash
git clone https://github.com/rohan-bhxtia/ClauseLens.git
cd ClauseLens
cp .env.example .env
```

### 3. 👉 Add your API key here

Open the `.env` file in the `ClauseLens` folder, replace `your_key_here` with your key, and save:

```text
GEMINI_API_KEY=your_key_here
```

### 4. Install and run

**Windows (PowerShell)**

```powershell
uv sync
npm.cmd install --prefix frontend
Start-Process powershell -ArgumentList "-NoExit","-Command","uv run uvicorn clauselens.api.main:app" -WorkingDirectory (Get-Location).Path
npm.cmd run dev --prefix frontend
```

**macOS (Terminal)**

```bash
uv sync
npm install --prefix frontend
(
  uv run uvicorn clauselens.api.main:app &
  trap "kill $! 2>/dev/null" EXIT INT TERM
  npm run dev --prefix frontend
)
```

Open **http://localhost:5173**. If it says "API offline", wait a few seconds and refresh.

**Run it again later:** go into the `ClauseLens` folder and repeat step 4.
</details>

<details>
<summary><b>🔌 API endpoints</b></summary>

Interactive docs are at **http://127.0.0.1:8000/docs** while the API runs.

| Endpoint | What it does |
|---|---|
| `GET /health` | Check the API is running |
| `POST /documents` | Upload a PDF (up to 10 MB) |
| `POST /documents/{id}/analyze` | Run the full analysis |
| `GET /documents/{id}/analysis` | Get the latest saved analysis |
| `POST /documents/{id}/ask` | Ask a question about the lease |

</details>

---

## 📊 Results

Measured against 75 hand-checked answers: 15 questions on each of 5 leases.

| What was measured | Result |
|---|---|
| Correct status (found / not stated / unclear) | **94.67%** (71/75) |
| Correct answer, when the lease states one | **96.30%** (52/54) |
| Quotes found on the cited page | **100%** (57/57) |
| Right clause in the top 3 search results | **100%** (55/55) |

> [!IMPORTANT]
> Early numbers, not general accuracy. All 5 leases are synthetic and cleanly formatted.
> The tests used embedding search, while the web app uses simpler TF-IDF search, which found the
> right clause in the top 3 for 83.6% of the same questions. Live results may be lower.

<details>
<summary><b>Reproduce the numbers · run the tests</b></summary>

```bash
uv run python eval/run_retrieval.py      # clause search
uv run python eval/score_extraction.py   # score the saved extraction run, no API calls
uv run python eval/run_extraction.py     # redo extraction with Gemini; overwrites the saved run

uv run pytest                            # backend: 140 tests
npm test --prefix frontend               # web app: 9 tests
```

</details>

<details>
<summary><b>🗂️ Project layout</b></summary>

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
```

</details>

---

## ⚠️ Known limits

- **Privacy:** lease text is sent to Google's Gemini API, and uploads are stored unencrypted on your machine. Personal details are not hidden, so use a sample lease.
- **Local use only:** there is no login, so don't put it on the public internet.
- **A verified quote is not a verified answer:** the check proves a sentence is in the PDF, not that it fully supports the answer.
- **Q&A is unmeasured:** it may decline a question the lease does answer.

**Not built yet:** one-command accuracy report · safety tests · personal-data protection · comparing two leases

The full build log, including mistakes and decisions, is in [PROGRESS.md](PROGRESS.md).


