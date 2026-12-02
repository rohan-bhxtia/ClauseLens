import { useCallback, useEffect, useRef, useState } from "react";
import { API_URL, ApiError, analyze, getAnalysis, health, uploadPdf } from "./api.js";
import Progress from "./components/Progress.jsx";
import Results from "./components/Results.jsx";
import UploadBox from "./components/UploadBox.jsx";

const STORE_KEY = "clauselens.last";
const MAX_BYTES = 10 * 1024 * 1024; // same limit as the backend

// Remember the last document so a refresh brings the results back.
const loadLast = () => {
  try {
    return JSON.parse(localStorage.getItem(STORE_KEY));
  } catch {
    return null;
  }
};
const saveLast = (doc) => {
  try {
    localStorage.setItem(STORE_KEY, JSON.stringify(doc));
  } catch {
    /* storage unavailable; the app still works */
  }
};
const clearLast = () => {
  try {
    localStorage.removeItem(STORE_KEY);
  } catch {
    /* ignore */
  }
};

export default function App() {
  // idle -> uploading -> analyzing -> done
  const [phase, setPhase] = useState("idle");
  const [doc, setDoc] = useState(null); // { id, filename }
  const [result, setResult] = useState(null);
  const [fromSaved, setFromSaved] = useState(false);
  const [error, setError] = useState("");
  const [apiUp, setApiUp] = useState(null); // null = checking
  const abortRef = useRef(null);

  const checkApi = useCallback(() => {
    setApiUp(null);
    health()
      .then(() => setApiUp(true))
      .catch(() => setApiUp(false));
  }, []);

  useEffect(checkApi, [checkApi]);

  // On first load, bring back the last analysis if there is one.
  useEffect(() => {
    const last = loadLast();
    if (!last?.id) return;
    const ctrl = new AbortController();
    setDoc(last);
    setPhase("analyzing");
    getAnalysis(last.id, ctrl.signal)
      .then((saved) => {
        setResult(saved);
        setFromSaved(true);
        setPhase("done");
      })
      .catch((err) => {
        if (err.name === "AbortError") return;
        if (err.status === 404) clearLast(); // server no longer knows it
        setDoc(null);
        setPhase("idle");
      });
    return () => ctrl.abort();
  }, []);

  async function handleFile(file) {
    setError("");
    if (!/\.pdf$/i.test(file.name) && file.type !== "application/pdf") {
      setError("Please choose a PDF file.");
      return;
    }
    if (file.size > MAX_BYTES) {
      setError("That file is larger than 10 MB. Please choose a smaller PDF.");
      return;
    }

    const ctrl = new AbortController();
    abortRef.current = ctrl;
    try {
      setPhase("uploading");
      const { document_id } = await uploadPdf(file, ctrl.signal);
      const next = { id: document_id, filename: file.name };
      setDoc(next);
      saveLast(next);

      setPhase("analyzing");
      let analysis;
      let saved = false;
      try {
        // The same file always gets the same id, so it may already be analyzed.
        analysis = await getAnalysis(document_id, ctrl.signal);
        saved = true;
      } catch (err) {
        if (!(err instanceof ApiError && err.status === 404)) throw err;
        analysis = await analyze(document_id, ctrl.signal);
      }
      setResult(analysis);
      setFromSaved(saved);
      setPhase("done");
    } catch (err) {
      if (err.name === "AbortError") return;
      setError(err.message);
      setPhase("idle");
      if (err.kind === "network") checkApi();
    }
  }

  async function reanalyze() {
    const ctrl = new AbortController();
    abortRef.current = ctrl;
    setError("");
    setPhase("analyzing");
    try {
      const analysis = await analyze(doc.id, ctrl.signal);
      setResult(analysis);
      setFromSaved(false);
      setPhase("done");
    } catch (err) {
      if (err.name === "AbortError") return;
      setError(err.message);
      setPhase(result ? "done" : "idle");
    }
  }

  function reset() {
    abortRef.current?.abort();
    clearLast();
    setDoc(null);
    setResult(null);
    setError("");
    setPhase("idle");
  }

  return (
    <>
      <header className="top">
        <div className="top-inner">
          <div className="brand">
            <svg viewBox="0 0 24 24" width="30" height="30" aria-hidden="true">
              <rect x="2" y="2" width="20" height="20" rx="6" fill="var(--accent)" />
              <circle cx="11" cy="11" r="4.2" fill="none" stroke="var(--on-accent)" strokeWidth="1.8" />
              <path d="M14.2 14.2 18 18" stroke="var(--on-accent)" strokeWidth="1.8" strokeLinecap="round" />
            </svg>
            <div>
              <h1>ClauseLens</h1>
              <p className="tagline">Know what you're signing before you sign it.</p>
            </div>
          </div>
          <div className="top-right">
            <span className="pill">Informational only, not legal advice</span>
            <span className={`api-status ${apiUp === null ? "wait" : apiUp ? "up" : "down"}`} role="status">
              <i aria-hidden="true" />
              {apiUp === null ? "Checking API" : apiUp ? "API connected" : "API offline"}
            </span>
          </div>
        </div>
      </header>

      <main className="wrap">
        {apiUp === false && (
          <div className="banner bad" role="alert">
            <div>
              <strong>Can't reach the ClauseLens API at {API_URL}.</strong>
              <p>
                Start it from the project folder with{" "}
                <code>uv run uvicorn clauselens.api.main:app --reload</code>
              </p>
            </div>
            <button type="button" className="btn" onClick={checkApi}>
              Try again
            </button>
          </div>
        )}

        {error && (
          <div className="banner bad" role="alert">
            <div>{error}</div>
            <button type="button" className="btn" onClick={() => setError("")}>
              Dismiss
            </button>
          </div>
        )}

        {phase === "idle" && <UploadBox onFile={handleFile} />}

        {(phase === "uploading" || phase === "analyzing") && (
          <Progress phase={phase} filename={doc?.filename} onCancel={reset} />
        )}

        {phase === "done" && result && (
          <Results
            doc={doc}
            result={result}
            fromSaved={fromSaved}
            onReanalyze={reanalyze}
            onReset={reset}
          />
        )}
      </main>

      <footer className="foot">
        <p>
          ClauseLens gives informational help only and is not legal advice. Lease text is sent to
          Google's Gemini API for analysis.
        </p>
      </footer>
    </>
  );
}
