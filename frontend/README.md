# ClauseLens web app

React (Vite) front end for the ClauseLens API. Upload a lease PDF, see the extracted terms with their
source quotes, risk flags, and ask questions about the lease.

## Run it (two terminals)

Needs Node 20.19+ or 22.12+.

```bash
# 1. API, from the repo root
uv run uvicorn clauselens.api.main:app --reload

# 2. Web app, from this folder
npm install
npm run dev
```

Open **http://localhost:5173** (use `localhost`, not `127.0.0.1`; the API's CORS setting only allows
`http://localhost:5173`).

## Test

```bash
npm test      # formatting logic, checked against a real analysis result
npm run build # production build
```

## Where things are

| File | What it does |
|---|---|
| `src/api.js` | Every call to the FastAPI backend, and friendly error messages |
| `src/format.js` | Turns the API's JSON into labels, rows and summary numbers (tested) |
| `src/App.jsx` | Upload, analyze and results flow |
| `src/components/` | Screens: upload, progress, flags, key terms, ask |

The API address is `http://127.0.0.1:8000` by default. Change it with `VITE_API_URL` (see `.env.example`).
