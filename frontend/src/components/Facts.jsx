import { useState } from "react";
import Badge from "./Badge.jsx";
import Quote from "./Quote.jsx";
import { buildRows, formatAnswer, summarize } from "../format.js";

function FactRow({ row }) {
  const { fact, error, check, reasons, needsReview, label } = row;

  let value;
  let tone = "";
  if (error) {
    value = "Could not extract";
    tone = "bad";
  } else if (fact.status === "found") {
    value = formatAnswer(row.id, fact.answer);
  } else if (fact.status === "not_stated") {
    value = "Not stated in this lease";
    tone = "muted";
  } else {
    value = "Unclear";
    tone = "warn";
  }

  return (
    <article className={`fact ${needsReview ? "review" : ""}`}>
      <div className="fact-top">
        <div>
          <h4 className="fact-label">{label}</h4>
          <p className={`fact-value ${tone}`}>{value}</p>
        </div>
        {needsReview && (
          <Badge tone="warn" title={reasons.join(", ")}>
            Needs review
          </Badge>
        )}
      </div>

      {fact?.line && <Quote text={fact.line} page={fact.page} check={check} />}

      {error && (
        <details className="tech">
          <summary>Technical detail</summary>
          <pre>{error}</pre>
        </details>
      )}
    </article>
  );
}

export default function Facts({ result }) {
  const [onlyReview, setOnlyReview] = useState(false);
  const groups = buildRows(result);
  const reviewCount = summarize(result).review;

  return (
    <section aria-labelledby="facts-h" className="stack">
      <div className="section-head">
        <h2 id="facts-h">Key terms</h2>
        <label className="toggle">
          <input
            type="checkbox"
            checked={onlyReview}
            onChange={(e) => setOnlyReview(e.target.checked)}
          />
          Show only items that need review ({reviewCount})
        </label>
      </div>

      {groups.map((group) => {
        const rows = onlyReview ? group.rows.filter((r) => r.needsReview) : group.rows;
        if (rows.length === 0) return null;
        return (
          <div key={group.title} className="stack">
            <h3 className="group-title">{group.title}</h3>
            <div className="facts">
              {rows.map((row) => (
                <FactRow key={row.id} row={row} />
              ))}
            </div>
          </div>
        );
      })}

      {onlyReview && reviewCount === 0 && (
        <p className="card muted">Nothing needs review.</p>
      )}
    </section>
  );
}
