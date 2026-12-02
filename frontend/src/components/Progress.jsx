import { useEffect, useState } from "react";

export default function Progress({ phase, filename, onCancel }) {
  const [seconds, setSeconds] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => setSeconds((s) => s + 1), 1000);
    return () => clearInterval(timer);
  }, []);

  const clock = `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
  const uploading = phase === "uploading";

  return (
    <section className="card progress" aria-live="polite">
      <div className="spinner" aria-hidden="true" />
      <div className="progress-body">
        <h2>{uploading ? "Uploading your PDF" : "Reading the lease"}</h2>
        <p className="muted">
          {filename ? <strong>{filename}</strong> : "Your file"}
          {uploading
            ? " is on its way to the server."
            : " is being read, and 15 key terms are being extracted and checked against the text."}
        </p>
        <ol className="steps">
          <li className={uploading ? "now" : "done"}>Upload the PDF</li>
          <li className={uploading ? "" : "now"}>Extract and check the key terms</li>
        </ol>
        {!uploading && (
          <p className="note">
            This can take a while, especially on Gemini's free tier. Keep this tab open.
          </p>
        )}
        <div className="row">
          <span className="clock">{clock}</span>
          <button type="button" className="btn" onClick={onCancel}>
            Cancel
          </button>
        </div>
      </div>
    </section>
  );
}
