// All talking to the FastAPI backend happens in this one file.
//
//   POST /documents                  upload a PDF            -> { document_id }
//   POST /documents/{id}/analyze     run the pipeline (slow) -> analysis JSON
//   GET  /documents/{id}/analysis    last saved analysis     -> analysis JSON
//   POST /documents/{id}/ask         question {question}     -> checked answer
//   GET  /health                                             -> { status: "ok" }

export const API_URL = (
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000"
).replace(/\/$/, "");

export class ApiError extends Error {
  constructor(message, { status = null, kind = "http", detail = null } = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status; // HTTP status, or null if we never got a response
    this.kind = kind; // "network" | "http"
    this.detail = detail; // the backend's own "detail" text, if any
  }
}

// FastAPI sends errors as {"detail": "text"} or, for 422, {"detail": [{msg, loc, ...}]}.
function detailText(detail) {
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail.map((d) => d?.msg || JSON.stringify(d)).join("; ");
  }
  return null;
}

function friendlyMessage(status, detail) {
  if (status === 413) return "That file is larger than 10 MB. Please choose a smaller PDF.";
  if (status === 415) return "Only PDF files are accepted.";
  if (status === 422) return detail ? `The server rejected the input: ${detail}` : "The server rejected the input.";
  if (status >= 500) {
    return (
      "The server hit an error while working on this lease. " +
      "If you are on Gemini's free tier, you may have hit its limit. Wait a minute and try again."
    );
  }
  return detail || `Request failed (HTTP ${status}).`;
}

async function request(path, options = {}) {
  let res;
  try {
    res = await fetch(API_URL + path, options);
  } catch (err) {
    if (err.name === "AbortError") throw err; // the user cancelled; not an error to show
    // fetch only throws when no response arrived at all: server down, wrong URL,
    // or the browser blocked it (CORS).
    throw new ApiError(
      `Can't reach the ClauseLens API at ${API_URL}. Check that the backend is running ` +
        "and that its CORS settings allow this page.",
      { kind: "network" },
    );
  }

  let data = null;
  try {
    data = await res.json();
  } catch {
    // empty or non-JSON body; fine
  }

  if (!res.ok) {
    const detail = detailText(data?.detail);
    throw new ApiError(friendlyMessage(res.status, detail), {
      status: res.status,
      kind: "http",
      detail,
    });
  }
  return data;
}

export const health = () => request("/health");

export function uploadPdf(file, signal) {
  const form = new FormData();
  form.append("file", file); // the backend's parameter is named "file"
  return request("/documents", { method: "POST", body: form, signal });
}

export const analyze = (docId, signal) =>
  request(`/documents/${docId}/analyze`, { method: "POST", signal });

export const getAnalysis = (docId, signal) =>
  request(`/documents/${docId}/analysis`, { signal });

export function ask(docId, question, signal) {
  return request(`/documents/${docId}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
    signal,
  });
}
