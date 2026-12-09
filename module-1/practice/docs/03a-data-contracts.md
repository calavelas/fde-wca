# Appendix to 03: Data Contracts (Scenario 2)

**Status:** draft 2

The exact formats, hashes and messages that [03](../scenario-02-specs.md#part-3-agent-specification) refers to.
A coding agent builds from this file plus the D-rules in 03. Types use a compact
TypeScript-like notation: `?` means optional, `|` means one of, `[]` means a list.
Every field not marked optional is required. Unknown fields are rejected.

## 1. Playbook (`playbook.json`)

The Playbook screen edits this file; lawyers never see JSON.
[playbook-v0.md](playbook-v0.md) is the same content as a readable document.

```ts
Playbook {
  version: string                     // "v0", "v1", "v1.1" …
  status: "draft" | "active" | "recalled"
  authored_by: string
  authored_by_role: "senior_lawyer" | "general_counsel"
  approved_by?: string                // required when status = "active"; must differ from authored_by (D-9)
  approved_by_role?: "senior_lawyer" | "general_counsel"   // required with approved_by
  model: string                       // pinned model id (03 D-2); not rendered into the prompt
  prompt_version: string              // version of the fixed instructions; not rendered into the prompt
  hotfix_until?: string               // YYYY-MM-DD, for a single-approver hotfix (D-9)
  topics: Topic[]                     // exactly: LC, IN, DP, IP, TM, SL, GL in v0
  g_rules: GRule[]
  worked_cases: WorkedCase[]
  tripwires: string[]                 // lower-case phrases, matched case-insensitively
  policy: Policy                      // read by code only; NOT sent to the model; NOT hashed
}
Topic {
  id: string                          // two capital letters
  name: string
  priority: 1 | 2 | 3
  required: "always" | "if_personal_data" | "never"
  look_for: string                    // guidance text for the agent
  rules: Rule[]                       // must include the reserved rule "<id>-NC", position "escalate"
}
Rule {
  id: string                          // "<topic>-S1", "<topic>-D2", "<topic>-E3", "<topic>-NC"
  position: "standard" | "deviation" | "escalate"
  text: string
  source: "ASSUMED" | string          // "CONFIRMED by <name>, <YYYY-MM-DD>"
}
GRule { id: string; flag_type: FlagType; raise_when: string; severity: "deviation" | "escalate" }
FlagType = "definition_override" | "carve_out" | "external_terms" | "missing_attachment"
         | "precedence" | "suspicious_text" | "other_risk"
WorkedCase { id: string; wording: string; trap: string; answer: string; why: string; source: string }
Policy {
  spot_check_rate: number             // 0.0–1.0
  high_value_threshold: number        // annual value, in policy_currency; > 0
  policy_currency: string             // ISO 4217, e.g. "USD"
  summary_first_mode: "off" | "trial" | "on"   // starting value only: the current mode is the latest
                                      // ModeChange in decisions.jsonl (03 D-5); "on" only by the general counsel
  summary_first_max_value: number     // annual value, in policy_currency; > 0; changes restart the run of passes
  summary_first_spot_check_rate: number // 0.0–1.0, default 0.2
  summary_first_rating_rate: number   // 0.0–1.0, default 0.1: continued ratings in mode "on" (03 D-5)
  // summary_first_mode "on" and summary_first_max_value: general counsel only;
  // "trial"/"off": senior lawyer or general counsel; code may only set "trial" (03 D-5);
  // publish carries summary_first_mode over from the active version (03 D-9)
  // every command that needs the mode reads it from decisions.jsonl, never from a playbook file
}
```

**System prompt rendering.** The model sees the fixed review instructions (03, D-2), then
the playbook rendered as Markdown in this order: topics with rules, G-rules, worked
cases. `policy`, `tripwires` and `status` are not rendered.

## 2. Deal context (`context.json`)

```ts
DealContext {
  deal_id: string                     // procurement request id; links versions of one deal
  vendor: string                      // vendor legal name, as procurement records it
  contract_type: "saas" | "services" | "license" | "other"
  annual_value?: number               // yearly spend in `currency`
  currency?: string                   // ISO 4217
  term_months?: number
  personal_data?: boolean
  critical_service?: boolean          // procurement: "the business stops if this vendor stops"
  fx_rate_to_policy_currency?: number // required when currency ≠ policy_currency
  fx_rate_date?: string               // YYYY-MM-DD
}
```

A missing optional field raises `flag:context_missing` (D-4); the `fx_` fields count
only when `currency` ≠ `policy_currency`. `deal_value_band` for the
case library is computed by code: `<50k`, `50k–250k`, `250k–1M`, `>1M`, on
`annual_value` × `fx_rate_to_policy_currency`. When the currency differs and the rate is
missing, the band is `unknown`, `high_value` is not computed, and `context_missing` is
raised, so the contract is at least `deviation`.

## 3. Agent output (D-2 structured output)

This JSON Schema is passed to the model as the structured-output format.

```json
{
  "type": "object", "additionalProperties": false,
  "required": ["summary", "definitions_lines", "topics", "flags"],
  "properties": {
    "summary": { "type": "string", "maxLength": 800 },
    "definitions_lines": { "type": "array", "items": { "type": "array", "items": { "type": "integer", "minimum": 1 }, "minItems": 2, "maxItems": 2 } },
    "topics": { "type": "array", "items": {
      "type": "object", "additionalProperties": false,
      "required": ["topic_id", "found", "clauses"],
      "properties": {
        "topic_id": { "type": "string" },
        "found": { "type": "boolean" },
        "clauses": { "type": "array", "items": {
          "type": "object", "additionalProperties": false,
          "required": ["rule_id", "verdict", "reason", "lines", "quote", "confidence", "vague_because"],
          "properties": {
            "rule_id": { "type": "string" },
            "verdict": { "enum": ["standard", "deviation", "escalate"] },
            "reason": { "type": "string", "maxLength": 400 },
            "lines": { "type": "array", "items": { "type": "integer", "minimum": 1 }, "minItems": 2, "maxItems": 2 },
            "quote": { "type": "string", "minLength": 3, "maxLength": 600 },
            "confidence": { "enum": ["high", "medium", "low"] },
            "vague_because": { "type": ["string", "null"], "maxLength": 300 }
          } } } } } },
    "flags": { "type": "array", "items": {
      "type": "object", "additionalProperties": false,
      "required": ["type", "rule_id", "topic_id", "reason", "lines", "quote"],
      "properties": {
        "type": { "enum": ["definition_override", "carve_out", "external_terms", "missing_attachment", "precedence", "suspicious_text", "other_risk"] },
        "rule_id": { "type": "string" },
        "topic_id": { "type": ["string", "null"] },
        "reason": { "type": "string", "maxLength": 400 },
        "lines": { "type": "array", "items": { "type": "integer", "minimum": 1 }, "minItems": 2, "maxItems": 2 },
        "quote": { "type": "string", "minLength": 3, "maxLength": 600 }
      } } }
  }
}
```

Schema-level failures (invalid JSON, wrong types, unknown keys) trigger the D-3 retry.
Content-level problems (missing or duplicated topics, unknown rule ids, a bad quote, a
`<topic>-NC` with confidence other than `high`) are handled item by item in D-3.

## 4. Review report (`report.json`)

```ts
Report {
  review_id: string                   // UUID
  revision: number                    // increments on a raise, a draft edit or a re-run only (03, D-7)
  deal_id: string
  contract_sha256: string
  playbook_version: string
  playbook_sha256: string
  model: string                       // exact model id used
  prompt_version: string              // version of the fixed instructions
  raw_response_ref: string            // stored raw model output, for audit
  state: State
  tier: "standard" | "deviation" | "escalate"
  route: "lawyer_approval" | "team_review" | "senior_lawyer"
  spot_check: boolean
  read_tier: "full" | "summary_first_trial" | "summary_first"   // 03, D-5
  category: 1 | 2 | 3 | 4             // 03 D-5: 1 summary read, 2 full read, 3 team review, 4 senior review
  summary_first_conditions: { value: boolean; no_personal_data: boolean; not_critical: boolean;
                              all_standard_high: boolean; no_flags_nc_raises: boolean;
                              definitions_valid: boolean }
  definitions_lines: [number, number][] // from the agent; shown in the summary-first view
  owner?: string                      // the lawyer who accepts the contract (D-5)
  blind_findings?: Missed[]           // spot-checked contracts: submitted before the report opens
  summary: string
  past_case_ids: string[]
  items: Item[]
  previous_review_id?: string
  removed_since_previous: string[]    // topic ids present before, absent now (D-6)
}
Item {
  item_id: string                     // see 03, D-3
  kind: "clause" | "missing" | "unchecked" | "flag" | "raise"
  topic_id: string | null
  rule_id: string | null
  status: "standard" | "deviation" | "escalate"
  reason: string
  lines: [number, number] | null      // null only for missing, unchecked, context flags, contract-level raises
  quote: string | null                // null in the same cases
  confidence: "high" | "medium" | "low" | null
  vague_because: string | null
  raised_by: "agent" | "code" | "person"
  changed: boolean | null             // null when there is no previous version
}
State = "RECEIVED" | "EXTRACTED" | "REVIEWED" | "AWAITING_ACCEPTANCE" | "AWAITING_FULL_REVIEW"
      | "AWAITING_SIGNOFF" | "MANUAL_REVIEW" | "STALE" | "RELEASED" | "SUPERSEDED"
      | "WITHDRAWN" | "EXTRACTION_FAILED" | "AGENT_ERROR"
```

## 5. Sign-offs (`signoffs.json`) and outbound draft (`redlines.json`)

```ts
Signoffs {
  review_id: string
  contract_sha256: string
  playbook_sha256: string
  acceptance?: {
    name: string; role: "lawyer" | "senior_lawyer" | "general_counsel"
    revision: number                   // the revision the acceptor saw
    timestamp: string                  // ISO 8601 UTC; orders ratings for the run of passes
    read: "full" | "summary_first"     // "full" for read_tier full or summary_first_trial, and always when spot_check
    provisional?: "accept" | "raise"   // trial: decision after the summary-first view only
    summary_first_rating?: { verdict: "pass" | "no_pass"; comment: string; missed: Missed[];
                             minutes_summary: number; minutes_full: number }   // required for summary_first_trial;
                                       // comment non-empty; missed non-empty when no_pass
    full_review: boolean               // true = read before seeing the AI report (spot-check)
    ai_missed: Missed[]                // empty list = nothing missed
  }
  items: { item_id: string; name: string; role: "lawyer" | "senior_lawyer" | "general_counsel";
           revision: number; redline_sha256: string | null; ai_missed: Missed[] }[]
}
Missed { lines: [number, number]; note: string }
Redlines {                            // the complete outbound change set
  accept_as_written: boolean           // true requires changes = []; false requires ≥ 1 change
  changes: { item_id: string; op: "replace" | "delete" | "insert_after"; lines: [number, number]; text: string }[]
}
// Line ranges are 1-based and inclusive. "replace" and "delete" act on lines[0]..lines[1];
// "insert_after" inserts after lines[1] (lines[0] = lines[1]). Changes may not overlap.
```

The paralegal writes each change in a per-item editor, never in a free Word file. The
app maps each change back to the original document and builds the package described in
03 D-7 rule 8 (a zip: the original Word file with the changes as tracked changes, or a
marked-up PDF, plus a cover sheet).

## 6. Decision log (`decisions.jsonl`) and case library (`cases.jsonl`)

```ts
Decision { review_id; contract_sha256; item_id: string | "contract"; rule_id: string | null;
           kind; raised_by: "agent" | "code" | "person"; agent_status; confidence;
           verdict: "agree" | "overturn"; name; role; note; timestamp }
ModeChange { kind: "summary_first_mode"; from: "off" | "trial" | "on"; to: "off" | "trial" | "on";
             by: string; role: string | "code"; reason: string; review_id: string | null; timestamp }
RunReset { kind: "summary_first_run_reset"; playbook_version: string; reason: string; timestamp }
Raise { kind: "raise_event"; review_id; item_id; to: "deviation" | "escalate"; by; role;
        spot_check: boolean; note; timestamp }   // every raise, with its required comment
// decisions.jsonl holds all four; summary-first ratings live on the acceptance (§5).
// The run of passes counts ratings with a timestamp after the latest no_pass,
// ModeChange to "trial" (by code or a person), or RunReset.
CaseRecord {
  case_id; deal_id; vendor; contract_type; deal_value_band; topics_hit: string[]; rules_hit: string[]
  playbook_version; agent_tier; final_lane; escalation_reason: string | null
  senior_verdict: "agree" | "overturn" | null; senior_comment: string | null
  outcome: "accepted" | "negotiated" | "vendor_withdrew" | "open"
  final_wording: { item_id: string; text: string }[]
  confirmed_by: string | null; in_eval_set: boolean; created_at; closed_at: string | null
}
```

## 7. Hashes and normalisation

| Value | Computed over |
| ----- | ------------- |
| `contract_sha256` | SHA-256 of the extracted UTF-8 text, line endings converted to `\n`, without the `L<n>: ` prefixes |
| `playbook_sha256` | SHA-256 of canonical JSON of the playbook **without `policy`, `status`, the four `*_by` fields, `model` and `prompt_version`** (the eval run records model and prompt separately) (keys sorted, separators `,` and `:`, UTF-8, no ASCII escaping) |
| `redline_sha256` | SHA-256 of the item's changes sorted by `lines[0]`, each written as `item_id + "\n" + op + "\n" + "<a>-<b>" + "\n" + text + "\n"` and concatenated. `text` is hashed **exactly as written** (no normalisation), so any edit changes the hash |
| `package_sha256` | SHA-256 of the outbound zip (03, D-7 rule 8) |

`normalised(s)`: Unicode NFC; curly quotes and apostrophes to straight; non-breaking and
other Unicode spaces to a plain space; every whitespace run to one space; trimmed.
Case-sensitive.

**Quote check (D-3):** take the contract lines from `lines[0]−2` to `lines[1]+2`
(clipped to the document), strip the `L<n>: ` prefixes, join with a single space,
normalise; the normalised quote must be a substring. Invalid ranges (start > end, or
beyond the document) fail the check.

## 8. CLI (prototype)

```sh
clause_check review  <contract.txt> <playbook.json> <report.json> --context <context.json>
                     [--previous-report <report.json> --previous <prev.txt>]
                     [--cases <cases.jsonl>] [--agent-response <attempts.json>]
clause_check raise   <report.json> (--item <item_id> | --lines <a>-<b> | --contract) --to <deviation|escalate> --by <name> --role <role> --note <text>
                     --playbook <playbook.json> --decisions <decisions.jsonl>   # logs the Raise; runs the category 1 fallback (03 D-5)
clause_check manual  <contract.txt> <playbook.json> <report.json> --context <context.json>   # creates a MANUAL_REVIEW report with no agent items
clause_check release <report.json> <playbook.json> <signoffs.json> [--redlines <redlines.json>] [--package-out <file>] [--decisions <decisions.jsonl>]
                     # --decisions is required for any summary-first candidate: it gives the current mode (D-7 rule 3), and a
                     # continued no_pass runs the category 1 fallback even if the release itself is blocked (exit 1 without it)
clause_check decide  <report.json> <decisions.jsonl> <item_id|contract> <agree|overturn> <name> <role> [note] [--playbook <playbook.json>]
                     # --playbook is required for a contract verdict on a spot-checked candidate (exit 1 without it)
clause_check mode    <playbook.json> <decisions.jsonl> <off|trial|on> --by <name> --role <role> --reason <text>
                     [--signoffs <dir>] [--accept-30] [--max-value <amount>]
                     # "on" needs --signoffs and role general_counsel; --max-value needs general_counsel and logs a RunReset
clause_check stats   <decisions.jsonl> [--reports <dir>] [--signoffs <dir>]   # M8 needs the reports; the run of passes needs the sign-offs
clause_check publish <playbook.json> --eval-manifest <manifest.json> --previous <active_playbook.json>
                     --decisions <decisions.jsonl> [--hotfix]   # diffs against the active version: hotfix scope, RunReset, mode carried over
clause_check ask     <report.json> <contract.txt> <playbook.json> <question> [--cases <cases.jsonl>] [--agent-response <answer.json>]
```

- `--agent-response` holds a JSON array of attempts, used in order (first = first call,
  second = the D-3 retry). Each element is a raw string, so invalid JSON can be
  replayed.
- `raise` rewrites `report.json` and bumps `revision`; `decide` appends to the log and
  does not.
- `--lines` creates an item `raise:<n>` with those lines, so a change on them is
  covered.
- `publish` runs D-9. Manifest: `{ eval_wording_files: string[], eval_run: { playbook_sha256,
  model, prompt_version, passed: boolean, report_path } }`. Publishing fails unless
  `eval_run.passed` is true for this playbook's hash, model and prompt. Worked cases must
  not repeat any normalised 12-word window from the wording files.
- `ask` answer format: `{ claims: { text: string, source: "contract" | "playbook" | "past_case",
  ref: string | null, lines: [number, number] | null, quote: string | null }[],
  absence: { sections_searched: string[] } | null }`.
- D-1's 2,000-character floor applies to CLI input too; fixtures are at least 2,000
  characters.

**Exit codes:** `0` done or released · `1` cannot run (bad input, invalid playbook,
`AGENT_ERROR`, refused verdict) · `2` release blocked.

## 9. Messages

| Code | Text (exact; `<…>` filled in) |
| ---- | ----------------------------- |
| `ACCEPTANCE_REQUIRED` | `acceptance: lawyer approval required` |
| `DRAFT_INVALID` | `draft: accept_as_written must match the changes` |
| `FULL_REVIEW_REQUIRED` | `acceptance: spot-checked contract needs full_review` |
| `READ_TIER_MISMATCH` | `acceptance: this contract needs read "<expected_read>"` |
| `RATING_REQUIRED` | `acceptance: trial candidate needs a summary-first rating with a comment (and missed lines for no_pass)` |
| `NO_SIGNOFF` | `<item_id>: no sign-off` |
| `WRONG_ROLE` | `<item_id>: needs <role>, signed by <role>` |
| `CONTRACT_MISMATCH` | `sign-offs are for a different contract` |
| `PLAYBOOK_MISMATCH` | `sign-offs are for a different playbook version` |
| `PLAYBOOK_RECALLED` | `playbook <version> recalled; review re-run required` |
| `REVISION_CHANGED` | `<item_id|acceptance>: review changed since sign-off (revision <a> vs <b>); re-check and sign again` |
| `DRAFT_REQUIRED` | `outbound draft required` |
| `UNMATCHED_REDLINE` | `redline on lines <a>–<b> has no review item; raise it first` |
| `REDLINE_CHANGED` | `<item_id>: redline changed after sign-off` |
| `READY` | `Ready to accept.` |
| `RELEASED` | `Counteroffer released.` |
| `EVIDENCE_NOT_FOUND` | `evidence not found in contract` |
| `NOT_ASSESSED` | `not assessed` |
| `UNKNOWN_RULE` | `unknown rule` |
| `REQUIRED_MISSING` | `required clause missing` |
| `NOT_COVERED` | `not covered by playbook` |
| `NEEDS_ATTENTION` | `needs attention: <vague_because>` |
