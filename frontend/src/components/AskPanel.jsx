import { useRef, useState } from "react";
import { ask } from "../api.js";
import Badge from "./Badge.jsx";
import Quote from "./Quote.jsx";

const SUGGESTIONS = [
  "What happens if I leave during the lock-in period?",
  "Who pays for repairs?",
  "Can the landlord keep part of my deposit?",
];

function Answer({ item }) {
  if (item.status === "loading") return <p className="muted">Looking through the lease…</p>;
  if (item.status === "error") return <p className="error-text">{item.error}</p>;

  const { answer, citation_checks: checks, grounded } = item.data;

  if (answer.status === "refused") {
    return (
      <div className="stack-sm">
        <Badge tone="neutral">Not answered</Badge>
        <p className="muted">{answer.reason}</p>
      </div>
    );
  }

  return (
    <div className="stack-sm">
      <p className="answer-text">{answer.answer}</p>
      <div>
        <Badge tone={grounded ? "good" : "warn"}>
          {grounded
            ? "Quotes exist in the PDF"
            : "Some quotes could not be matched to the PDF"}
        </Badge>
        {grounded && (
          <p className="muted small">
            This only confirms the quotes are real. Check that they cover every part of the answer.
          </p>
        )}
      </div>
      {answer.citations.map((c, i) => (
        <Quote key={i} text={c.quote} page={c.page} check={checks[i]} />
      ))}
    </div>
  );
}

export default function AskPanel({ docId }) {
  const [text, setText] = useState("");
  const [items, setItems] = useState([]); // newest first
  const nextId = useRef(1);
  const busy = items.some((i) => i.status === "loading");

  function patch(id, change) {
    setItems((list) => list.map((i) => (i.id === id ? { ...i, ...change } : i)));
  }

  async function submit(raw) {
    const question = raw.trim();
    if (question.length < 3 || busy) return;
    const id = nextId.current++;
    setItems((list) => [{ id, question, status: "loading" }, ...list]);
    setText("");
    try {
      const data = await ask(docId, question);
      patch(id, { status: "done", data });
    } catch (err) {
      patch(id, { status: "error", error: err.message });
    }
  }

  return (
    <section aria-labelledby="ask-h" className="stack">
      <h2 id="ask-h">Ask about this lease</h2>

      <form
        className="ask-form"
        onSubmit={(e) => {
          e.preventDefault();
          submit(text);
        }}
      >
        <label htmlFor="question" className="sr-only">
          Your question
        </label>
        <input
          id="question"
          type="text"
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="For example: Who pays the electricity bill?"
          minLength={3}
          maxLength={500}
          autoComplete="off"
        />
        <button type="submit" className="btn primary" disabled={busy || text.trim().length < 3}>
          {busy ? "Asking…" : "Ask"}
        </button>
      </form>

      <div className="chips">
        {SUGGESTIONS.map((s) => (
          <button key={s} type="button" className="chip" disabled={busy} onClick={() => submit(s)}>
            {s}
          </button>
        ))}
      </div>

      {items.length > 0 && (
        <ul className="qa-list">
          {items.map((item) => (
            <li key={item.id} className="card">
              <p className="qa-question">{item.question}</p>
              <Answer item={item} />
            </li>
          ))}
        </ul>
      )}

      <p className="note">
        Answers use only the text of this lease and may be wrong. Informational only, not legal
        advice.
      </p>
    </section>
  );
}
