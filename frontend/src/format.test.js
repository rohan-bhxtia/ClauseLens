// Run with:  npm test
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

import {
  buildRows,
  describeCheck,
  formatAnswer,
  ruleTitle,
  sortFlags,
  summarize,
} from "./format.js";

// A real analysis result from the API (lease_06, before the page fix).
const lease06 = JSON.parse(
  readFileSync(new URL("./fixtures/lease_06_analysis.json", import.meta.url), "utf8"),
);

test("formats each answer shape the API can return", () => {
  assert.equal(formatAnswer("monthly_rent", 28000), "₹28,000");
  assert.equal(formatAnswer("security_deposit", 112000), "₹1,12,000"); // Indian grouping
  assert.equal(formatAnswer("lock_in", { amount: 6, unit: "months" }), "6 months");
  assert.equal(formatAnswer("tenant_notice", { amount: 1, unit: "months" }), "1 month");
  assert.equal(formatAnswer("auto_renewal", false), "No");
  assert.equal(formatAnswer("lock_in_applies_to", "both"), "Both");
  assert.equal(formatAnswer("agreement_type", "leave_and_licence"), "Leave and licence");
  assert.equal(formatAnswer("rent_increase", { percent: 8, when: "on_renewal" }), "8% on renewal");
});

test("maintenance can name a payer without an amount", () => {
  assert.equal(formatAnswer("maintenance", { amount: null, payer: "landlord" }), "Paid by landlord");
  assert.equal(
    formatAnswer("maintenance", { amount: 2000, payer: "landlord" }),
    "₹2,000, paid by landlord",
  );
});

test("no answer gives null", () => {
  assert.equal(formatAnswer("maintenance", null), null);
});

test("quote checks are described in words", () => {
  assert.equal(describeCheck("verified", 2).text, "Quote found on page 2");
  assert.equal(describeCheck("wrong_page", 1).tone, "warn");
  assert.equal(describeCheck("not_found", 1).tone, "bad");
  assert.equal(describeCheck("not_applicable", null), null);
});

test("flags are sorted high, medium, low", () => {
  const order = sortFlags(lease06.flags).map((f) => f.severity);
  assert.deepEqual(order, ["high", "medium", "low"]);
  assert.equal(ruleTitle("high_deposit"), "High security deposit");
  assert.equal(ruleTitle("some_new_rule"), "Some new rule");
});

test("every field from the API ends up in exactly one row", () => {
  const groups = buildRows(lease06);
  const ids = groups.flatMap((g) => g.rows.map((r) => r.id));
  assert.equal(ids.length, 15);
  assert.equal(new Set(ids).size, 15);
  assert.deepEqual(groups.map((g) => g.title), ["Money", "Term and exit"]);
});

test("rows carry the review state", () => {
  const rows = buildRows(lease06).flatMap((g) => g.rows);
  const lockIn = rows.find((r) => r.id === "lock_in");
  assert.equal(lockIn.needsReview, true);
  assert.equal(lockIn.check, "wrong_page");
  assert.equal(rows.find((r) => r.id === "monthly_rent").needsReview, false);
});

test("summary counts match the API output", () => {
  const s = summarize(lease06);
  assert.equal(s.total, 15);
  assert.equal(s.found, 14);
  assert.equal(s.notStated, 1);
  assert.equal(s.review, 8);
  assert.equal(s.flags, 3);
  assert.deepEqual(s.severity, { high: 1, medium: 1, low: 1 });
});

test("an extraction error becomes a row too", () => {
  const result = { facts: {}, errors: { late_fee: "failed after repair" }, quote_checks: {}, review: [], flags: [] };
  const [group] = buildRows(result);
  assert.equal(group.rows[0].id, "late_fee");
  assert.equal(group.rows[0].error, "failed after repair");
  assert.equal(summarize(result).failed, 1);
});
