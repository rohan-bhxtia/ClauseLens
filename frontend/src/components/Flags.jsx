import Badge from "./Badge.jsx";
import Quote from "./Quote.jsx";
import { ruleTitle, sentence, sortFlags } from "../format.js";

export default function Flags({ flags }) {
  const sorted = sortFlags(flags);

  return (
    <section aria-labelledby="flags-h" className="stack">
      <h2 id="flags-h">Risk flags</h2>

      {sorted.length === 0 ? (
        <p className="card muted">
          None of the risk rules were triggered. That does not mean the lease is safe. The
          rules only check a few things.
        </p>
      ) : (
        <ul className="flags">
          {sorted.map((flag, i) => (
            <li key={`${flag.rule_id}-${i}`} className={`flag sev-${flag.severity}`}>
              <div className="flag-head">
                <Badge tone={flag.severity}>{sentence(flag.severity)}</Badge>
                <h3>{ruleTitle(flag.rule_id)}</h3>
              </div>
              <p>{flag.message}</p>
              {flag.evidence && <Quote text={flag.evidence} page={flag.page} />}
            </li>
          ))}
        </ul>
      )}

      <p className="note">
        Flags come from fixed rules applied to the extracted terms. They point at things worth
        a closer look, not at legal problems.
      </p>
    </section>
  );
}
