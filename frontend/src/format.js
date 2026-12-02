// Pure helpers: turn the API's JSON into text and rows the screen can show.
// No React in here, so it is easy to test (see format.test.js).

export const GROUPS = [
  {
    title: "Money",
    fields: [
      "monthly_rent",
      "security_deposit",
      "deposit_refund_time",
      "late_fee",
      "rent_increase",
      "maintenance",
    ],
  },
  {
    title: "Term and exit",
    fields: [
      "agreement_type",
      "total_length",
      "lock_in",
      "lock_in_applies_to",
      "tenant_notice",
      "landlord_notice",
      "tenant_can_leave_early",
      "landlord_can_end_early",
      "auto_renewal",
    ],
  },
];

export const LABELS = {
  agreement_type: "Agreement type",
  monthly_rent: "Monthly rent",
  security_deposit: "Security deposit",
  deposit_refund_time: "Deposit refund time",
  late_fee: "Late fee",
  rent_increase: "Rent increase",
  maintenance: "Maintenance charges",
  total_length: "Agreement length",
  lock_in: "Lock-in period",
  lock_in_applies_to: "Lock-in applies to",
  tenant_notice: "Tenant's notice period",
  landlord_notice: "Landlord's notice period",
  tenant_can_leave_early: "Tenant can leave early",
  landlord_can_end_early: "Landlord can end early",
  auto_renewal: "Auto-renewal",
};

const MONEY_FIELDS = new Set(["monthly_rent", "security_deposit", "late_fee"]);

const RULE_TITLES = {
  long_lock_in: "Long lock-in",
  notice_imbalance: "Unequal notice periods",
  high_deposit: "High security deposit",
  steep_rent_increase: "Steep rent increase",
  missing_deposit_refund_time: "No deposit refund time",
  landlord_early_termination: "Landlord can end the lease early",
};

const WHEN = {
  every_year: "every year",
  on_renewal: "on renewal",
  conditional: "under certain conditions",
};

const AGREEMENT_TYPES = { rent: "Rent agreement", leave_and_licence: "Leave and licence" };

const SEVERITY_ORDER = { high: 0, medium: 1, low: 2 };

export function sentence(text) {
  const s = String(text ?? "").replace(/_/g, " ").trim();
  return s ? s[0].toUpperCase() + s.slice(1) : "";
}

export function rupees(n) {
  return "₹" + Number(n).toLocaleString("en-IN");
}

function duration({ amount, unit }) {
  // "1 months" -> "1 month"
  const word = amount === 1 && unit.endsWith("s") ? unit.slice(0, -1) : unit;
  return `${amount} ${word}`;
}

// answer = the "answer" part of one fact. Its shape depends on the field.
export function formatAnswer(field, answer) {
  if (answer === null || answer === undefined) return null;
  if (typeof answer === "boolean") return answer ? "Yes" : "No";
  if (typeof answer === "number") {
    return MONEY_FIELDS.has(field) ? rupees(answer) : String(answer);
  }
  if (typeof answer === "string") {
    if (field === "agreement_type") return AGREEMENT_TYPES[answer] ?? sentence(answer);
    return sentence(answer);
  }
  if ("amount" in answer && "unit" in answer) return duration(answer);
  if ("percent" in answer) return `${answer.percent}% ${WHEN[answer.when] ?? answer.when}`;
  if ("payer" in answer) {
    const who = `paid by ${answer.payer}`;
    return answer.amount == null ? sentence(who) : `${rupees(answer.amount)}, ${who}`;
  }
  return JSON.stringify(answer);
}

export function ruleTitle(ruleId) {
  return RULE_TITLES[ruleId] ?? sentence(ruleId);
}

export function sortFlags(flags = []) {
  return [...flags].sort(
    (a, b) => (SEVERITY_ORDER[a.severity] ?? 9) - (SEVERITY_ORDER[b.severity] ?? 9),
  );
}

// What the quote check means, in words. `page` is the page the answer cites.
export function describeCheck(check, page) {
  switch (check) {
    case "verified":
      return { tone: "good", text: `Quote found on page ${page}` };
    case "wrong_page":
      return { tone: "warn", text: `Quote exists in the PDF, but not on page ${page}` };
    case "not_found":
      return { tone: "bad", text: "Quote not found in the PDF" };
    default:
      return null;
  }
}

// One screen row per extracted field, grouped under headings.
export function buildRows(result) {
  const facts = result.facts ?? {};
  const errors = result.errors ?? {};
  const checks = result.quote_checks ?? {};

  const reasons = {};
  for (const item of result.review ?? []) {
    (reasons[item.field] ??= []).push(item.reason);
  }

  const known = new Set(GROUPS.flatMap((g) => g.fields));
  const extra = [...new Set([...Object.keys(facts), ...Object.keys(errors)])].filter(
    (f) => !known.has(f),
  );
  const groups = extra.length ? [...GROUPS, { title: "Other", fields: extra }] : GROUPS;

  return groups
    .map((g) => ({
      title: g.title,
      rows: g.fields
        .filter((f) => f in facts || f in errors)
        .map((f) => ({
          id: f,
          label: LABELS[f] ?? sentence(f),
          fact: facts[f] ?? null,
          error: errors[f] ?? null,
          check: checks[f] ?? null,
          reasons: reasons[f] ?? [],
          needsReview: (reasons[f]?.length ?? 0) > 0,
        })),
    }))
    .filter((g) => g.rows.length > 0);
}

// Numbers for the summary tiles.
export function summarize(result) {
  const facts = Object.values(result.facts ?? {});
  const errors = Object.keys(result.errors ?? {});
  const flags = result.flags ?? [];
  const severity = { high: 0, medium: 0, low: 0 };
  for (const f of flags) severity[f.severity] = (severity[f.severity] ?? 0) + 1;

  return {
    total: facts.length + errors.length,
    found: facts.filter((f) => f.status === "found").length,
    notStated: facts.filter((f) => f.status === "not_stated").length,
    unclear: facts.filter((f) => f.status === "unclear").length,
    failed: errors.length,
    review: new Set((result.review ?? []).map((r) => r.field)).size,
    flags: flags.length,
    severity,
  };
}
