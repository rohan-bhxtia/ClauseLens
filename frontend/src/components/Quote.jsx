import Badge from "./Badge.jsx";
import { describeCheck } from "../format.js";

// The exact sentence from the lease, shown like a highlighted line on paper.
// `check` (optional) is the verifier's verdict for this quote and its page.
export default function Quote({ text, page, check }) {
  const verdict = check ? describeCheck(check, page) : null;

  return (
    <blockquote className="quote">
      <p>
        <span className="hl">{text}</span>
      </p>
      <footer>
        {verdict ? (
          <Badge tone={verdict.tone}>{verdict.text}</Badge>
        ) : (
          page != null && <span className="quote-page">Page {page}</span>
        )}
      </footer>
    </blockquote>
  );
}
