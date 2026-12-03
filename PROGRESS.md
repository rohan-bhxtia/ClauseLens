# ClauseLens — Progress

Started: 2026-10-19 · Plan: 10 build days + 3 buffer days (counting build days, not calendar days)

## Versions

| Version | Day | What you can do with it |
|---|---|---|
| v0.1 | 1 | 15 questions in code + checked answers (gold) for 5 leases + tests |
| v0.2 | 2 | Read PDFs and split them into clauses with page numbers |
| v0.3 | 3 | Talk to Gemini reliably (retry, backup model, response cache) |
| v0.4 | 4 | Find the right clauses for a question (accuracy measured) |
| v0.5 | 5 | AI fills the 15 facts; each checked against the PDF; first accuracy number |
| v0.6 | 6 | Classifier (is this a lease?) + risk checks + human review of unsure answers |
| v0.7 | 7 | Ask questions, get answers with clause citations; backend API |
| v0.8 | 8 | One-command accuracy report; safety tests; hide personal data |
| v0.9 | 9 | Web page |
| v1.0 | 10 | GitHub-ready: README, diagram, real numbers, demo |
| extra | 11–13 | Catch up first; then compare two leases |

## Day 1 — DONE (2026-10-24)

Built:
- Project set up with uv (pyproject.toml, uv.lock, .gitignore)
- `src/clauselens/schemas/lease.py` — 15 questions + 3 rules (found / not_stated / unclear), written by Rohan
- `eval/gold/lease_01..05.json` — 75 answers, every quoted line verified to exist on its page, reviewed by Rohan
- `tests/test_lease.py` — gold files valid + checker rejects broken data
- First git commit

Test results: all tests passed.

Found:
- ₹ symbol extracts incorrectly from some PDFs → handled on Day 2
- Tests caught a real bug: "licence" vs "license" spelling mismatch
- All 5 leases are GPT-made, clean style → add 3–5 real public templates later
- `late_fee` is not_stated in all 5 leases → cannot be scored yet

Decisions:
- Every fact = answer + exact line + page + status
- v1 = leases only; other contract types = new schema file later
- Cut from v1: deposit-deduction reasons list; names/addresses never extracted
- Classifier (doc type) is separate from LLM Router

## Day 2 — DONE (2026-10-24 → 2026-10-27)

Built:
- Added Gemini (`google-genai`), `python-dotenv` and `docling`
- First Gemini API call works — `gemini-3.1-flash-lite`, key read from `.env`
- `scripts/peek_raw.py` — converts lease PDFs into text with Docling
- `scripts/peek_items.py` — inspects Docling labels and page numbers
- `src/clauselens/schemas/clause.py` — `Block_format` and `Clause_format`
- `src/clauselens/ingest/parser.py`:
  - `parse_pdf()` converts PDFs into blocks with page numbers
  - `clean_text()` fixes the corrupted rupee symbol and escaped underscores
  - `normalize()` standardizes whitespace and quotation marks for comparisons only
- `src/clauselens/ingest/chunker.py`:
  - `groupBlocks_toClauses()` groups blocks at headings
  - Text before the first heading becomes "Preamble"
  - Each clause retains its starting page
- `scripts/realPass_chunker.py` — runs the chunker on leases 02–05 and checks clause counts
- Parser and chunker unit tests

Real PDF results:
- lease_02 = 17 clauses
- lease_03 = 18 clauses
- lease_04 = 17 clauses
- lease_05 = 18 clauses
- All matched the expected counts.

Test results: 27 passed.

Found:
- Docling reads headings, clause numbers and paragraphs correctly
- ₹ came out as "n" (e.g. "n32,000") → fixed in `clean_text()`
- Sub-clause identifiers are now preserved as strings (e.g. "2.1", "2.10", "2.1.3")

Cleaned up:
- `src/clauselens/schemas/1.py` deleted
- `scratch/` removed from git and ignored; files remain on disk
- `.DS_Store` ignored

## Day 3 — DONE (2026-10-28 → 2026-11-03): LLM Router

Built:
- `src/clauselens/config.py`:
  - `Settings` reads the Gemini key and options from `.env`
  - Primary model: `gemini-3.1-flash-lite`
  - Backup model: `gemini-3.5-flash-lite`
  - Retry count, wait times, request timeout and cache directory
  - `get_settings()` loads settings once and reuses them
- `src/clauselens/llm/router.py`:
  - `LLMResult` — stores response text, model, input/output/thought tokens and latency
  - `make_client()` — creates the Gemini client with a timeout and disables SDK retries
  - `call_gemini()` — makes one Gemini call and rejects empty responses
  - `call_with_retry()` — checks the cache first, then retries temporary API failures
  - `call_with_fallback()` — tries the primary model and switches to the backup when appropriate
- `src/clauselens/llm/cache.py`:
  - Creates a SHA-256 cache key from the model, prompt and system instruction
  - Saves responses as JSON files
  - Retrieves previously saved responses
- `scripts/try_router.py` — manually checks the backup model, normal primary call and forced fallback
- `tests/unit/test_router.py` — automated router tests using mocked Gemini responses

Test results:
- 34 passed
- 6 deprecation warnings from Docling/Pydantic dependencies
- Router unit tests cover cache hits, cache writes, retries, non-retryable errors and fallback behaviour
- Manual Gemini checks confirmed that both models work and the fallback path is reached

Found:
- SDK retries could multiply our own retries → disabled SDK retries
- A 404 (invalid model name) cannot be fixed by retrying the same model → fallback handles it
- Cache hits avoid repeating identical requests

Decisions:
- Stay on the Gemini free tier
- No pricing configuration or cost logging in the router
- Router remains separate from lease-specific extraction logic
- Router unit tests use mocks; real Gemini calls are checked separately through `scripts/try_router.py`

Build days used: 3 of 13

## Day 4 — DONE (2026-11-17 → 2026-11-20): Clause Retrieval

Built:
- `src/clauselens/retrieval/questions.py` — retrieval questions for the 15 lease facts, with keywords
- `src/clauselens/retrieval/metrics.py` — gold-clause matching and Hit@k rules
- `src/clauselens/retrieval/tfidf.py` — TF-IDF baseline retriever with per-lease filtering
- `src/clauselens/retrieval/embeddings.py` — `EmbeddingRetriever`:
  - Embeds clauses with `sentence-transformers/all-MiniLM-L6-v2`
  - Stores them in a Chroma vector DB (cosine distance) with lease_id, clause index, number, title and page
  - Rebuilds the `lease_clauses` collection on each run so stale clauses never leak into results
  - Searches only within the requested lease; rejects unknown lease_ids and k < 1
- `eval/run_retrieval.py` — measures Hit@1/3/5 against the gold evidence and prints every miss
- `scripts/try_embeddings.py` — quick manual check of the embedding model (renamed from `test_embeddings.py` so pytest doesn't collect it)
- Tests for questions, gold-clause matching, metrics, TF-IDF and embeddings (lease isolation, unknown lease, invalid k)

Results (55 question–lease pairs, 5 synthetic leases):

| Method | Query | Hit@1 | Hit@3 | Hit@5 |
|---|---|---|---|---|
| TF-IDF | question only | 69.1% (38/55) | 83.6% (46/55) | 90.9% (50/55) |
| TF-IDF | + keywords | 76.4% (42/55) | 92.7% (51/55) | 92.7% (51/55) |
| Dense (Chroma) | question only | 74.5% (41/55) | 96.4% (53/55) | 98.2% (54/55) |
| Dense (Chroma) | + keywords | 80.0% (44/55) | 100% (55/55) | 100% (55/55) |

Test results:
- 60 passed
- Warnings are deprecation notices from Docling/Pydantic dependencies

Found:
- Reusing an existing Chroma collection kept old clauses around → delete and recreate it on every build
- Chroma rejects `None` metadata values → untitled clauses store `""` as title
- A file named `scripts/test_*.py` gets picked up by pytest → renamed to `try_embeddings.py`
- Question-only misses were in lease_02 (agreement_type, rent_increase); adding keywords fixed both

Decisions:
- No BM25 + RRF and no reranker: dense hit@3 is 96.4% (question only) and 100% (with keywords), above the ~90% threshold. Revisit if real, messier leases are added.
- Chroma instead of Qdrant, and sentence-transformers (all-MiniLM-L6-v2) instead of FastEmbed: chosen for familiarity and schedule. This deviates from the original stack; swapping is one file because the interface is `search(lease_id, query, k)`.

Known gaps:
- Only 55 pairs on 5 synthetic, clean-style leases: results are indicative, not general.
- Keywords were written before measuring, but the misses were read afterwards. More keyword tuning on these same 55 would overfit.
- agreement_type has more than one valid evidence clause (the title clause also says it); the metric counts only the gold clause.
- TF-IDF with a query that matches nothing returns clauses in original order, which means nothing.

Build days used: 4 of 13

## Day 5 — DONE (2026-11-20 → 2026-11-25): Structured Fact Extraction

Built:
- `src/clauselens/extraction/prompt.py` — `build_extraction_prompt()`: question + the 3 retrieved clauses (page and title shown), rules for found / not_stated / unclear, one exact quoted sentence, amounts as plain digits
- `src/clauselens/extraction/extract.py` — `extract_fact()`:
  - Takes the schema from the `LeaseFacts` field type, so there are no 15 hand-written schemas
  - Calls the router with `response_schema`; Pydantic validates the reply into a typed `Fact`
  - Invalid reply → one repair retry with the Pydantic error added to the prompt, then `ExtractionError`
- `src/clauselens/extraction/verify.py` — `build_page_text()` and `verify_quote()`: checks the quote against the whole PDF page (not only the retrieved clauses); returns verified / wrong_page / not_found / not_applicable
- `src/clauselens/extraction/scoring.py` — comparison rules, written before looking at results: durations compared in days (1 month = 30 days, 1 year = 360), dict answers must match every gold key, everything else exact; a line matches gold if either normalized line contains the other
- Router change: `response_schema` argument (JSON mode via `response_json_schema`) passed through `call_gemini`, `call_with_retry` and `call_with_fallback`; the cache key includes the schema only when one is given, so old cached keys stay valid
- `scripts/try_extract.py` — one question on one lease, prints the typed Fact
- `eval/run_extraction.py` — 5 leases × 15 questions: retrieve top 3 → extract → verify; saves `eval/results/extraction_run1.json` after every question; one failed question does not stop the run
- `eval/score_extraction.py` — scores run 1 against gold with fixed denominators
- Tests: `test_extract.py` (3, fake router), `test_verify.py` (5), `test_scoring.py`, `test_router.py` updated for the schema argument

Test results:
- 80 passed, 21 warnings (deprecation notices from Docling/Pydantic dependencies); run on Mac with `uv run pytest -q`
- New this day: extraction (3), verification (5), scoring, and router tests updated for the response schema

Results (run 1: 5 synthetic leases, 75 pairs. Not a general accuracy):

| Metric | Result |
|---|---|
| Status accuracy | 71/75 (94.67%) |
| Answer accuracy (gold found only) | 52/54 (96.30%) |
| Stayed quiet when nothing was stated | 17/20 (85.00%) |
| Quote verified on the cited page | 57/57 (100%) |
| Line matches gold | 51/55 (92.73%) |
| Page matches gold | 55/55 (100%) |
| Extraction errors | 1 |
| Quote check outcomes | verified 57, wrong_page 0, not_found 0 |

Status confusion: found→found 53, found→unclear 1, not_stated→not_stated 17, not_stated→unclear 2, not_stated→ERROR 1, unclear→unclear 1.

The 5 misses, with causes (read from the saved results):
- lease_03 landlord_can_end_early: gold found, predicted unclear. Clauses 7A (60 days) and 7B (90 days) conflict on notice; both say the landlord can end early. Model was over-cautious. Real model miss.
- lease_04 landlord_can_end_early: gold false, predicted true. Both used the "termination for material breach" sentence; the question does not say "without cause". Question wording gap.
- lease_05 maintenance and deposit_refund_time: gold not_stated, predicted unclear. The lease text itself says it does not specify these, so unclear is defensible. Gold-definition gap between not_stated and unclear.
- lease_05 late_fee: the one error. Gemini returned status found with a null answer; the repair attempt returned the same. Pydantic correctly rejected it.

The 4 line mismatches are alternate but valid evidence (for example lease_02 agreement_type quotes the title where gold quotes the fee line), not fabricated quotes.

Found:
- Asking for a format in the prompt gave loose text ("Page 1", "N/A"); a response schema gave real integers and nulls
- The cache key must include the schema, or typed and untyped calls would return each other's cached replies
- Retrying with the same prompt would hit the cached bad reply → the repair prompt includes the error, so it is a new request
- Gemini sometimes says "found" with an empty answer when it means "not stated"; the repair step fixed this once (lease_05 deposit_refund_time, which became unclear with the same quoted sentence) and failed once (lease_05 late_fee)
- `verified` only proves the sentence exists on the cited page, not that it supports the answer
- The first primary-model call hit a 503 (overload) and the router used the backup model; the backup accepted the schema

Decisions:
- Run 1 is the baseline. The prompt was not tuned on these 5 leases. If a rule such as "if the lease says it is unspecified, use not_stated" is added later, it is reported as a separate run, labelled as changed after seeing run 1 misses.
- Gold files were not edited after seeing results.
- `response_json_schema` with a plain schema dict is used instead of passing the Pydantic class
- LangGraph retry workflow stays out of v0.5; the single repair retry covers the small version
- Quote check uses the whole PDF page, independent of retrieval

Known gaps:
- Only 5 synthetic, clean-style leases (75 pairs): results are indicative, not general accuracy
- Some calls in the run were served by the backup model (at least lease_02 total_length); the results file does not record which model answered
- A quote that spans a page break would be reported as not_found
- No unit test that the response schema changes the cache key (skipped by choice)
- Two gold cases (lease_05 maintenance, deposit_refund_time) sit on the not_stated vs unclear boundary; one question (landlord_can_end_early) is ambiguous
- agreement_type and conflict cases have more than one valid evidence line; the metric counts only the gold line
- Extraction errors from Gemini API failures are recorded per question, but this run had none (the only error was an invalid reply)

Build days used: 5 of 13 (Day 5 took 6 calendar days, 2026-11-20 → 2026-11-25)

## Day 6 — DONE (2026-11-25 → 2026-11-27): Classifier, Risk Checks, Human Review

Built:
- `src/clauselens/classify/classifier.py` — `classify_document()`:
  - Sends the first 3000 characters of page 1 to Gemini through the existing router
  - Response schema `DocClassification`: `doc_type` (residential_lease / other_contract / not_a_contract) + one-sentence `reason`
  - Pydantic rejects any `doc_type` outside the three allowed values
- `src/clauselens/risk/rules.py` — deterministic risk rules over extracted facts (no LLM):
  - `long_lock_in` (medium): lock-in over 180 days
  - `notice_imbalance` (medium): tenant notice longer than landlord notice
  - `high_deposit` (high): deposit over 3× monthly rent
  - `steep_rent_increase` (medium): rent increase over 10%
  - `unclear_exit_terms`: deposit refund time not found (medium); landlord can end early (low)
  - Rules only use facts with status `found`; durations reuse `DAYS_PER_UNIT` from scoring
  - Each flag carries the evidence line and page from the fact it came from
  - `check_risks()` runs all rules and returns one list
- `src/clauselens/risk/review.py` — `needs_review()` sends a field to human review when: extraction errored, status is unclear, or the quote check was wrong_page / not_found
- `scripts/try_classifier.py` — classifies lease_01 with real Gemini
- `scripts/try_risk.py` — runs the risk rules on the saved run-1 facts (no API calls)
- Tests: `test_classifier.py` (2, fake router), `test_rules.py` (16), `test_review.py` (6)

Test results:
- 104 passed, 21 warnings (deprecation notices from Docling/Pydantic dependencies); `uv run pytest -q`
- New this day: 24 tests (classifier 2, risk rules 16, review 6)

Risk flags on run-1 facts (`scripts/try_risk.py`):

| Lease | Flags |
|---|---|
| lease_01 | landlord_early_termination (low) |
| lease_02 | long_lock_in (medium), high_deposit (high), landlord_early_termination (low) |
| lease_03 | none |
| lease_04 | missing_deposit_refund_time (medium), landlord_early_termination (low) |
| lease_05 | missing_deposit_refund_time (medium), landlord_early_termination (low) |

Found:
- lease_04 landlord_early_termination is a false flag: it comes from the Day 5 extraction miss (gold false, predicted true). Rules are only as good as the facts they read.
- lease_03 gets no landlord_early_termination flag because extraction said unclear; review catches it instead of the rules
- Missing deposit-refund flags have no evidence line or page, because they are about something the lease does not say

Decisions:
- Risk checks are plain Python rules with fixed thresholds, not LLM judgments: same facts always give the same flags, and every flag points to a quoted line
- Thresholds (180 days, 3× rent, 10%) are set by hand as reasonable defaults, not legal limits
- Rules skip anything not `found`; unsure answers go to human review instead of being guessed at
- Classifier reads only the start of page 1 to keep calls small

Known gaps:
- Classifier has not been measured: no set of non-lease documents to test it against yet; only checked by hand on lease_01
- Risk rules are not scored against hand-checked flags; the table above is a read-through, not an accuracy number
- A stray empty folder `src/clauselens/classify.py/` exists next to `classify/` and should be removed
- `needs_review()` can list the same field twice (for example unclear and quote not verified)

Build days used: 6 of 13

## Day 7 — DONE (2026-11-28 → 2026-12-02): Question Answering with Citations, Backend API

Built:
- `src/clauselens/qa/schema.py` — `Citation` (clause_id, quote, page) and `Answer` (answered / refused). Pydantic rules: answered needs a non-empty answer and at least one citation; refused must have neither
- `src/clauselens/qa/answer.py` — `answer_question()`: sends the question and retrieved clauses through the existing router with a response schema. No clauses → refuses without calling Gemini; a reply that breaks the rules → refusal
- `src/clauselens/qa/verify.py` — `check_answer()`: checks every cited quote with the Day 5 verifier; `grounded` is true only if all quotes are verified on their cited pages
- `src/clauselens/pipeline.py` — connects Days 2–7:
  - `analyze_document()`: parse → classify → stop if not a residential lease → extract 15 facts → verify quotes → risk rules → human review
  - `ask_document()`: parse → retrieve top 3 clauses → answer or refuse → verify citations
- `src/clauselens/storage/db.py` — SQLite tables for documents, analyses and questions
- `src/clauselens/api/main.py` — FastAPI backend:

| Endpoint | What it does |
|---|---|
| `GET /health` | Health check |
| `POST /documents` | Upload a PDF (max 10 MB, must start with `%PDF`); the ID is a hash of the file, so the same file is stored once |
| `POST /documents/{id}/analyze` | Run the full analysis and save it |
| `GET /documents/{id}/analysis` | Return the latest saved analysis |
| `POST /documents/{id}/ask` | Answer a question (3–500 characters) and save the result |

- `scripts/try_qa.py` — asks one question about one lease from the terminal
- Tests: `test_qa_schema.py` (7), `test_answer.py` (5, fake router), `test_qa_verify.py` (3), `test_db.py` (6), `test_api.py` (10, mocked pipeline and database)

Test results:
- 135 passed, 21 warnings (deprecation notices from Docling/Pydantic dependencies); `uv run pytest -q`
- New this day: 31 tests

Real API run (lease_06, a new 4-page lease uploaded through the API; a manual check, not an accuracy number):
- Analysis: classified as residential_lease, 15/15 facts returned, 0 extraction errors, 3 risk flags (notice_imbalance, high_deposit, landlord_early_termination)
- Quote checks: 6 verified, 8 wrong_page, 1 not_applicable; the 8 wrong_page facts went to human review
- Questions: 9 asked → 6 answered and grounded, 1 answered but not grounded (wrong_page), 2 refused
- The swimming pool question was correctly refused. The penalty question was wrongly refused: the lease has a late fee of ₹200 per day, but retrieval did not return that clause

Found:
- lease_06 is split into only 8 clauses, and one holds almost all the terms (about 5,000 characters, pages 1–2). Its headings are inline ("Rent: ...", "Lock-in Period: ..."), so the chunker does not split on them
- A clause keeps only its starting page, so quotes from page 2 were cited as page 1. This caused the 8 wrong_page results; the quotes themselves exist in the PDF
- The verifier caught these wrong pages instead of passing them as grounded
- lease_06 is the first lease with a stated late fee, so `late_fee` can be scored once it has a gold file
- The local database and an uploaded PDF had been committed to git → untracked, and `data/uploads/` and `data/*.db` are now ignored

Decisions:
- Refuse rather than guess: an invalid model reply becomes a refusal, with no repair retry for Q&A
- An answer that fails the quote check is still returned, with `grounded: false`, so the caller can see why
- The API uses TF-IDF, not the Chroma retriever
- SQLite for storage: one local file, no server to run

Known gaps:
- Page numbers are unreliable for clauses that span pages; the chunker needs inline-heading splits or per-block pages
- The pipeline uses TF-IDF with the question text only, the weakest Day 4 setup (Hit@3 83.6%, against 96.4% for dense with the same queries)
- Q&A has no gold questions yet, so answer and refusal accuracy are not measured
- `grounded` only proves the quotes exist on the cited pages, not that they support the answer
- `pipeline.py` has no unit tests of its own; the API tests mock it
- Gemini failures (after retries and backup) are not handled in the API: the request returns a 500, and an analysis loses the facts already extracted
- Every request parses the PDF again
- No login, and questions can return names and addresses → personal-data protection is Day 8
- The PDF and database removed from tracking are still in git history

Build days used: 7 of 13

## Day 9 — DONE (2026-12-02 → 2026-12-03): Web Page, Page-Number Fix, README

Done before Day 8, which is still open.

Built:
- `frontend/` — React (Vite) web app on top of the Day 7 API:
  - Upload by file picker or drag and drop, with PDF and 10 MB checks
  - Progress screen with a timer and a cancel button
  - Summary tiles: risk flags, terms found, needs review
  - Risk flags sorted by severity, with the quoted line and page
  - 15 key terms in groups, each with its quote, page and check result, plus a "needs review" filter
  - Ask panel with suggested questions, citations and a clear "Not answered" state
  - Reopens the last analysis after a refresh; shows when the API is offline
- `find_quote_page()` in `extraction/verify.py` — when a quote exists on a different page from the one cited, the real page is taken from the PDF text. Used for both facts and Q&A citations
- CORS setting in the API for `http://localhost:5173`
- `README.md` rewritten: setup and run commands, how it works, results, API, known limits, and a place for the demo video
- Tests: `test_page_fix.py` (5) and `frontend/src/format.test.js` (9)

Test results:
- Backend: 140 passed, 21 warnings (`uv run pytest -q`)
- Web app: 9 passed (`npm test`); production build works
- `eval/score_extraction.py` gives the same run-1 numbers as Day 5
- Manual check with real Gemini: one question on lease_01 was answered and its quote verified. The primary model returned a 503 and the backup model answered

Found:
- "All quotes found in the PDF" sounded like the answer itself was proven → the badge now says "Quotes exist in the PDF", with a note to check that they cover the whole answer

Decisions:
- Docker removed: the project runs with two commands (uvicorn and Vite)
- The API allows only `http://localhost:5173`, so Vite stops with an error if that port is busy instead of moving to another

Closed from Day 7:
- Wrong page numbers for clauses that span pages are now corrected when the quote exists in the PDF. The chunker itself is unchanged, so leases with inline headings still become a few very large clauses

Known gaps:
- lease_06 analysis has not been recorded again since the page fix; the saved fixture is from before it
- If the same quote appears on several pages, a wrong citation is corrected to the first one
- The web app has tests for formatting only, not for the screens
- Measured results used dense retrieval, but the app still uses TF-IDF with the question text only
- The remaining Day 7 gaps still apply (Q&A not measured, Gemini failures return a 500, PDF parsed on every request, no login)

Build days used: 8 of 13

## Remaining Days

Day 8 — Accuracy report, safety tests and personal-data protection. **Not started.**

Day 10 — README and architecture diagram done on Day 9. Demo video still to add.

Days 11–13 — Buffer, catch-up and lease comparison.

---

**Current milestone:** ClauseLens works end to end in the browser: upload a lease, see 15 key terms with checked quotes, risk flags and items to review, and ask questions with citations. Extraction on 5 synthetic leases: status 94.67%, answer 96.30%, 57/57 quotes verified. Next: the demo video, then Day 8 (accuracy report, safety tests and personal-data protection).
