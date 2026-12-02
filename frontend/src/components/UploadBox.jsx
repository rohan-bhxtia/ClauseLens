import { useRef, useState } from "react";

export default function UploadBox({ onFile }) {
  const inputRef = useRef(null);
  const [dragging, setDragging] = useState(false);

  function pick(files) {
    if (files && files[0]) onFile(files[0]);
  }

  return (
    <section className="card upload" aria-labelledby="upload-h">
      <h2 id="upload-h">Check a rental agreement</h2>
      <p className="muted">
        Upload an Indian residential rent agreement as a PDF. ClauseLens pulls out the key
        terms, shows the exact sentence each one came from, and flags risky clauses.
      </p>

      <label
        className={`dropzone ${dragging ? "dragging" : ""}`}
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragging(false);
          pick(e.dataTransfer.files);
        }}
      >
        <input
          ref={inputRef}
          type="file"
          accept="application/pdf,.pdf"
          onChange={(e) => {
            pick(e.target.files);
            e.target.value = ""; // lets you pick the same file again
          }}
        />
        <svg viewBox="0 0 24 24" width="34" height="34" aria-hidden="true">
          <path
            d="M6 2h8l5 5v13a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z M14 2v5h5 M8 13h8 M8 17h5"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.6"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
        <span className="dz-text">
          <strong>Choose a PDF</strong> or drop it here
          <small>PDF only, up to 10 MB</small>
        </span>
      </label>

      <p className="note">
        Text from your lease is sent to Google's Gemini API for analysis. Use a sample or
        synthetic lease if it contains real names or addresses.
      </p>
    </section>
  );
}
