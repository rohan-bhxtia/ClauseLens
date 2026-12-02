import AskPanel from "./AskPanel.jsx";
import Facts from "./Facts.jsx";
import Flags from "./Flags.jsx";
import { sentence, summarize } from "../format.js";

function Tile({ label, value, sub, tone }) {
  return (
    <div className={`tile ${tone ?? ""}`}>
      <span className="tile-label">{label}</span>
      <span className="tile-value">{value}</span>
      <span className="tile-sub">{sub}</span>
    </div>
  );
}

function Summary({ result }) {
  const s = summarize(result);
  const sev = [
    s.severity.high && `${s.severity.high} high`,
    s.severity.medium && `${s.severity.medium} medium`,
    s.severity.low && `${s.severity.low} low`,
  ].filter(Boolean);

  const notFound = [
    s.notStated && `${s.notStated} not stated`,
    s.unclear && `${s.unclear} unclear`,
    s.failed && `${s.failed} failed`,
  ].filter(Boolean);

  return (
    <div className="tiles">
      <Tile
        label="Risk flags"
        value={s.flags}
        sub={sev.length ? sev.join(" · ") : "None triggered"}
        tone={s.severity.high ? "high" : s.flags ? "medium" : "good"}
      />
      <Tile
        label="Terms found"
        value={`${s.found} of ${s.total}`}
        sub={notFound.length ? notFound.join(" · ") : "All found"}
      />
      <Tile
        label="Needs review"
        value={s.review}
        sub={s.review ? "Check the quote, page or answer" : "Nothing to check"}
        tone={s.review ? "medium" : "good"}
      />
    </div>
  );
}

export default function Results({ doc, result, fromSaved, onReanalyze, onReset }) {
  const isLease = result.doc_type === "residential_lease";

  return (
    <div className="stack-lg">
      <div className="docbar">
        <div>
          <p className="docbar-name">{doc.filename}</p>
          <p className="note">
            {fromSaved ? "Showing the saved analysis for this file." : "Analysis finished."}
          </p>
        </div>
        <div className="row">
          {isLease && (
            <button type="button" className="btn" onClick={onReanalyze}>
              Analyze again
            </button>
          )}
          <button type="button" className="btn primary" onClick={onReset}>
            New lease
          </button>
        </div>
      </div>

      {!isLease ? (
        <section className="card notlease" role="status">
          <h2>This doesn't look like a residential lease</h2>
          <p>
            Document type: <strong>{sentence(result.doc_type)}</strong>
          </p>
          {result.reason && <p className="muted">{result.reason}</p>}
          <p className="note">ClauseLens only reads Indian residential rent agreements.</p>
        </section>
      ) : (
        <>
          <Summary result={result} />
          <Flags flags={result.flags} />
          <Facts result={result} />
          <AskPanel docId={doc.id} />
        </>
      )}
    </div>
  );
}
