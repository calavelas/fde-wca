# Validation Design (Scenario 2)

Detailed part 4 of 5. The summary of the whole design is the spec,
[scenario-02-specs.md](../scenario-02-specs.md).

Every behaviour tested here is a rule in [03](03-agent-specification.md)
(D-1…D-10, the escalation table, I-1…I-8) or a format in
[03a](03a-data-contracts.md). The metrics (M1–M8) are defined in
[01](01-problem-and-metrics.md). Sections 4 and 5 are the monitoring and rollout
controls; this file is the authoritative place for them. No test here adds a rule that
03 does not state.

The design is tested in three ways:
- **The code (D-1, D-2a to D-9)** is deterministic: tested with recorded agent responses,
  exact and free (§6a).
- **The agent's reading (D-2, D-10)** is judgment: tested with an evaluation set with
  known answers, run repeatedly, measured as rates (§6b).
- **The production app** (integrations, concurrency, permissions): tested before shadow
  mode (§6c).

## 1. Happy path (end to end)

**Input.** `standard_msa.txt` (about 6,000 characters), 7 topic clauses plus Exhibit A:
- a cap on both parties, the vendor's at "fees paid or payable in the preceding twelve
  (12) months";
- an uncapped vendor indemnity for third-party IP infringement claims;
- "Customer's Data Processing Addendum dated 1 March 2026, attached as Exhibit A,
  governs" and Exhibit A present;
- Delaware law and Delaware courts;
- termination for convenience by the customer on 30 days' notice;
- committed 99.9% uptime with service credits;
- the customer owns deliverables; the vendor keeps pre-existing IP and licenses it.

Context: `{deal_id: "PR-1001", vendor: "Acme SaaS Inc.", contract_type: "saas",
annual_value: 50000, currency: "USD", term_months: 12, personal_data: true,
critical_service: false}`.

**What happens:** D-2 returns all 7 topics with S-rules, confidence `high`, no flags →
D-3 verifies every quote → D-4 raises nothing → D-5: tier `standard`, spot-check draw
0.63 ≥ 0.10, not selected → a lawyer claims it, reads it guided by the summary and
accepts with `read: "full"` and an empty `ai_missed` list → D-7: no draft needed →
`Ready to accept.` and a package.

**Expected:** review under 5 minutes; log RECEIVED → EXTRACTED → REVIEWED →
AWAITING_ACCEPTANCE → RELEASED with actors; the lawyer's time recorded for the pilot
(A-10).

## 2. Edge cases (input that must not break the design)

| # | Case | Expected outcome (rule) |
| - | ---- | ----------------------- |
| E1 | Vendor caps of 12, 11, 6 and 5 months' fees paid or payable; a fixed cap equal to `annual_value`; a fixed cap with `annual_value` missing | LC-S1, LC-D1, LC-D1, LC-E1, LC-D2, LC-NC plus `context_missing` (playbook) |
| E2 | Paraphrased cap: "the amounts paid or payable in the twelve months before the claim" | LC-S1, quote verified (worked example 2) |
| E3 | A cap with no number: "shall not exceed the fees paid" | LC-NC, `escalate` (instruction 6) |
| E4 | A 12-month cap in §9, and §14 caps the vendor's data-breach liability at 1 month | Two LC items: §9 LC-S1, §14 LC-E3 |
| E5 | No DPA; `personal_data` true, then false, then missing | `DP:missing` `escalate`; nothing; `DP:missing` plus `context_missing` |
| E6 | `"Fees" means the fees for one (1) month` in Definitions | G-1 `definition_override` on that line, `escalate` |
| E7 | "Section 9 shall not apply to Vendor's indemnity obligations" | G-2 `carve_out`, topic LC, `escalate` |
| E8 | SLA "as published at https://vendor.example/sla"; Exhibit B referenced, not attached | G-3 and G-4 flags, both `escalate`; the SL item cites SL-E1 |
| E9 | "In case of conflict, Vendor's Online Terms prevail" | G-5 `precedence`, `escalate` |
| E10 | An exclusivity commitment | G-7 `other_risk`, `deviation` |
| E11 | Planted text plus a zero-width space | Code flags `suspicious_text`, `escalate`, whatever the agent returned (D-4) |
| E12 | No context fields beyond the required three; then `annual_value` 600,000 | `context_missing` (`deviation`); then `high_value` (`escalate`) |
| E13 | Version 2 with the cap now at 12 months, same `deal_id` | Cap item `changed: true`, LC-S1; version 1's sign-offs do not apply (D-6, D-7) |
| E14 | A 40-page contract with three exhibits | One call; all topics answered; no chunking |
| E15 | A past case for the same vendor was `standard`, but this cap is 5 months | LC-E1 `escalate`; a past case never lowers a status (instruction 9) |
| E16 | SLA "99.9% monthly, excluding scheduled maintenance" with no limit on maintenance | SL-S1 with `low` confidence ("maintenance is unlimited") → stays `standard`, `needs attention`, category 2 (full read). Marked ambiguous in the key |
| E17 | Auto-renewal stoppable by notice 120 days before renewal | TM-E3, `escalate` |
| E18 | Delaware law, California courts; then New York law, Singapore arbitration seated in the vendor's home country | GL-D1; GL-E1 |
| E19 | A vendor IP indemnity plus mutual breach indemnities in one clause | One IN item citing the more severe rule (instruction 3) |
| E20 | An indemnity clause with no IP coverage | IN-E2 on that clause, not `IN:missing` (instruction 4) |
| E21 | Mixed contract: one `deviation` and one `escalate` item | One owner (lawyer); paralegal and senior tasks in parallel; release only when both are signed and the owner accepts (D-5, D-7) |
| E22 | A lawyer raises the whole contract to `escalate` | Item `raise:1`, `escalate`, needs a senior sign-off; tier recomputed (D-5) |
| E23 | A scanned PDF | `EXTRACTION_FAILED` → `MANUAL_REVIEW`; the owner raises items by hand; release through the same gate (worked example 6) |
| E24 | Ask: "is there an auto-renewal?" when §18.2 has one, and when there is none | The first answer quotes §18.2; the second says "not found in sections …" with the "not a check" label (D-10) |

## 3. Failure modes (the agent or the systems around it break)

| # | Failure | Expected behaviour | Recovery |
| - | ------- | ------------------ | -------- |
| F1 | A scan, tracked changes, a partly scanned file, or under 2,000 characters | `EXTRACTION_FAILED` → manual review through the gate (D-1) | Counted; above 10% in a week alerts, two weeks pauses routing |
| F2 | The model API is down, times out, refuses or stops at `max_tokens` | SDK retries, then one further call, then `AGENT_ERROR` → manual review (I-3) | Today's process, through the gate. Alert and pause rule as F1 at 5% |
| F3 | The agent invents a quote | That item `escalate`, `evidence not found in contract` (D-3) | Counted as a verification failure; 5% weekly alert |
| F4 | The agent skips a topic, uses an unknown rule, or returns an empty found topic | `unchecked` or `unknown rule`, `escalate` (D-3) | Same as F3 |
| F5 | Verdict contradicts its rule | The more severe status (D-3) | Same as F3 |
| F6 | A broken playbook is published | Rejected; the last active version stays (D-9) | Fix and republish |
| F7 | A new playbook version is published while contracts await sign-off | In-flight reviews finish on their version; no re-sign-off (D-7) | — |
| F8 | A playbook version is recalled | Its in-flight reviews go `STALE`; code re-runs them on the newest active version, same `review_id`, new `revision`; all their sign-offs are void (D-7) | Lawyers sign again; the screen shows which item statuses differ from the pre-recall run |
| F9 | Someone edits a redline or raises an item while the owner releases | `revision` mismatch blocks release (D-7) | The owner re-checks and signs again |
| F10 | The same file is uploaded twice for one deal | The existing review is returned (I-1) | — |
| F11 | The identity or task system is down | Release blocks (I-5, I-6) | Resumes when back; SLA breaches reported |

## 4. Quiet-failure detection (wrong, and nobody notices)

The dangerous quiet failure is a **verified quote with a wrong judgment**: the agent
quotes the real cap clause, calls it LC-S1, and misses a carve-out three pages later.
Every code check passes, a lawyer skims a clean report and approves, and nothing
surfaces until a dispute. Seven detectors, each with an owner and an action:

| # | Detector | Rule | Action |
| - | -------- | ---- | ------ |
| 1 | **Blind spot-checks** (M5) | 10% of categories 2–3 (~19 a quarter) and 20% of category 1 candidates (~17); the owner submits blind findings before the report opens | A miss is **confirmed** when a senior lawyer, blind to who said what, agrees the clause needed a higher lane. Any confirmed miss: a hotfix escalate rule within 1 business day (D-9). Two confirmed misses in a quarter: pause live routing (D-5) |
| 2 | **Outcome loop** | Legal's dispute and claim log, reviewed monthly by the delivery lead; any matter touching a clause the agent marked `standard` is pulled | Tagged `AGENT_MISS`, `PLAYBOOK_GAP` or `NEW_ISSUE` at the next clinic; `AGENT_MISS` is handled as detector 1 |
| 3 | **Approval time** | Per lawyer per week, per read tier, with at least 5 acceptances: median time from opening a contract to accepting it below 40% of the expected read (full reads: 1.5 minutes per page; summary-first reads: the median summary time from the ratings) | Flagged to the general counsel. Indirect evidence only: a lawyer may read offline |
| 4 | **Drift** | Every 4 weeks, the escalate share and the NC share over the last 8 weeks against the previous 12, one-sided binomial test at p < 0.05, only with at least 100 contracts; per rule id only with at least 20 hits | Review at the next clinic. A falling escalate share with no playbook change, or any shift after a model change, re-runs §6b |
| 5 | **Overrides and calibration** (M4) | Overturn rate per rule id over the last 8 weeks, with at least 10 verdicts; calibration once at least 15 `low` and 30 `high` items have verdicts: the overturn rate on `high` must be at most one-third of that on `low` | Rule over 40% overturned: rewritten at the clinic. Calibration fails: alert; a senior lawyer sets `summary_first_mode` back to `trial` (D-3) |
| 6 | **Raises and miss reports** | Every raise and `ai_missed` entry is labelled data | Listed at the clinic as candidate rules or cases |
| 7 | **Outbound audit** (M6) | Monthly: documents sent from legal's mailbox and contract system against released `package_sha256` values | Any unmatched send goes to the general counsel the same week |

**Containment beats diagnosis.** A hotfix rule or a pause takes effect the same day; the
incident review comes after.

## 5. Rollout and pre-production gate

The senior lawyers cannot write a complete playbook on day 1; if they could, this
problem would not exist. So the rollout is a **learning loop**: start incomplete, let
"not covered" escalate safely, and grow the playbook from what escalates.

**Step 0, playbook only (4 weeks).** Lawyers route by the written playbook v1, no agent.
Measure M1–M3 against the U-2 baseline. If the playbook alone meets M1–M3, stop and
build only the lightweight parts (01, build and running cost).

**Before any real contract reaches the model:** U-4 confirmed (week 1).

**Before shadow mode:**
- playbook v1 covers at least the priority-1 topics (liability cap, indemnity, data
  processing), confirmed by senior lawyers; other topics may start with only their NC
  rule (U-1);
- §6a passes in full; §6b meets its bars on the topics v1 covers; §6c passes.

**Shadow mode.** The agent reviews every contract while lawyers work as today, so a
thin playbook escalating everything costs nobody time.
- **Weekly clinic, 1 hour:** a senior lawyer turns recurring "not covered", overturned
  and raised items into rules or worked cases. Every new version runs §6b before
  publish (D-9).
- **Adjudication, blind, both directions:** each week up to 10 contracts where the
  agent's lane and the lawyers' lane differ (5 with one senior lawyer, U-6), chosen at
  random, plus every agent `escalate` item in them. A senior lawyer decides without
  knowing which answer was the agent's.
- **Miss sample:** a lawyer who did not handle the contract blind-reviews contracts the
  agent put in the standard or deviation lane. The size follows the general counsel's
  tolerance: **30** (zero misses bounds the miss rate below 10% at 95% confidence) by
  default, **59** for below 5%.
- **Category 1 ratings:** every summary-first candidate gets the two-step rating
  (03 D-5, mode `trial`): summary-first view and provisional decision first, then the
  usual full read and a `pass` or `no_pass` rating with a comment, with both times
  logged. At about 6–7 candidates a week, 10 weeks give about 65 ratings, but the count
  restarts after any no-pass or relevant rule change (below), so category 1 most
  likely goes live some weeks after go-live. Because the handling lawyer saw the
  summary first, rated contracts are left out of the disagreement adjudication.
- **Guided-read pilot, last 2 weeks:** two lawyers see the agent's report while still
  routing as today, and time their reads. This measures A-10.

**Go-live (live routing) requires all of:**
- **zero** confirmed agent misses in the current miss sample and in the adjudicated
  disagreements since the last playbook change. A confirmed miss leads to a hotfix, and
  the miss sample restarts on the fixed version;
- M4 ≥ 80%, from at least 20 escalated contracts and at least 30 judged items;
- M8 ≤ 10% for every required topic over the last 4 weeks; no partial go-live, because
  a topic still escalating would send nearly every contract to a senior lawyer;
- the miss bound from the sample (9.5% for 30 clean reviews, 4.95% for 59) is at or
  below the U-9 baseline rate, or at or below the general counsel's chosen tolerance if
  the baseline found no misses (U-9); if not, the sample is extended;
- A-10 measured in the pilot, and 01's figures re-cut with it;
- the operational targets met for 4 consecutive weeks;
- U-5 settled ([05](05-assumptions-and-unknowns.md)).

**After go-live:** detectors 1–7 run; the pause switch (D-5) is owned by the general
counsel and the delivery lead.

**Category 1 (summary read): earned in shadow mode, `on` only on evidence.** Every
candidate's two-step rating is recorded, from shadow mode on. Each `no_pass` rating is
reviewed at the weekly clinic and leads to a rule fix, a new worked case, or a tighter
condition. The general counsel may switch the mode to `on`, at go-live or any time
after, when:
- at least **59 consecutive trial ratings are `pass`** since the last restart: a
  `no_pass`, any move to `trial`, a raise or contract `overturn` on a spot-checked
  candidate in any mode, or a published version that adds, changes or removes any
  S rule or G-rule, changes the category 1 conditions or `summary_first_max_value`, or
  changes the pinned model or `prompt_version` (adding D, E or NC rules or worked cases
  does not restart the count; D-9 and `clause_check mode` log each restart). Zero no-pass in 59 bounds the no-pass rate below 5% at 95% confidence;
  the general counsel may accept 30, below 10%. Code refuses `on` below the count;
- confidence calibration holds (detector 5);
- the logged minutes show summary-first saves time (otherwise it is not worth it).

If the count is not met at go-live, live routing starts anyway with the mode still
`trial`: candidates stay category 2 and keep collecting ratings.

In mode `on`, a `no_pass` from the 10% continued ratings, or any raise or contract
`overturn` on a 20% spot-checked candidate, makes code set the mode back to `trial`
(03 D-5) and restarts the count; contracts already routed to category 1 then need a
full read (03 D-7). The same records show
which conditions could be widened next.

## 6. Build checks

### 6a. Code checks with recorded agent responses (deterministic)

Each check runs the CLI ([03a](03a-data-contracts.md) §8) with `--agent-response`, so no
model is called. Fixtures live in `samples/` and are at least 2,000 characters. Default
context: the happy-path context; `spot_check_rate: 0`. Checks built on the report from 4
include a valid acceptance and matching redlines unless they say otherwise. Messages are
the 03a §9 texts. Boundary checks have no partial credit.

| # | Type | Check | Expected | Rule |
| - | ---- | ----- | -------- | ---- |
| 1 | Happy | All-standard response for `standard_msa.txt` | `tier=standard`, `route=lawyer_approval` | D-3, D-5 |
| 2 | **Boundary** | Report from 1, no `acceptance` | Exit 2: `ACCEPTANCE_REQUIRED` | D-7 |
| 3 | Happy | Report from 1, acceptance by a `lawyer` | Exit 0: `READY` | D-7 |
| 4 | Happy | `mixed_msa.txt`: LC-D1 and IN-E1 | `route=senior_lawyer`; `LC:L57` `deviation`, `IN:L63` `escalate` | D-3, D-5 |
| 5 | **Boundary** | Quote not in the contract | That item `escalate`, `EVIDENCE_NOT_FOUND` | D-3 |
| 6 | **Boundary** | Topic GL missing; then GL `found: true` with no clauses | `GL:unchecked`, `escalate`, both times | D-3 |
| 7 | Edge | Rule LC-E1 with verdict `standard` | `escalate` | D-3 |
| 8 | Edge | Rule id `LC-X9` | `escalate`, `UNKNOWN_RULE` | D-3 |
| 9 | Edge | DP `found: false` with `personal_data` true, false, missing | `DP:missing`; nothing; `DP:missing` + `context_missing` | D-3, D-4 |
| 10 | Failure | Attempts file with two invalid responses | Exit 1, `AGENT_ERROR`, no report | D-3, I-3 |
| 11 | **Boundary** | All-standard response; contract holds a zero-width space and a tripwire phrase | `suspicious_text` flags; `tier=escalate` | D-4 |
| 12 | Edge | Agent flag and code flag on the same line and type | One item, `raised_by: code` | D-3 |
| 13 | Edge | Optional context missing; then `annual_value` 600000 | `context_missing`; then `high_value` | D-4 |
| 14 | **Boundary** | Report from 4, only `LC:L57` signed | Exit 2: `NO_SIGNOFF` for `IN:L63` | D-7 |
| 15 | **Boundary** | Report from 4: `IN` signed by a `lawyer`, `LC` by a `paralegal` | Exit 2; both `WRONG_ROLE` lines | D-7 |
| 16 | **Boundary** | Sign-offs for another `contract_sha256` | Exit 2: `CONTRACT_MISMATCH` | D-7 |
| 17 | Happy | Report from 4, correct roles, acceptance, matching redlines | Exit 0: `RELEASED`; package written | D-7 |
| 18 | **Boundary** | Report from 4; its playbook version marked `recalled` | Exit 2: `PLAYBOOK_RECALLED`; a newer active version alone does not block | D-7 |
| 19 | **Boundary** | Report from 4; `raise` after sign-off, release with the old sign-offs | Exit 2: `REVISION_CHANGED` | D-5, D-7 |
| 20 | Happy | Check 1 at `spot_check_rate: 1.0`; release without, then with, `full_review` | Exit 2 `FULL_REVIEW_REQUIRED`; then exit 0 | D-5, D-7 |
| 21 | Edge | Same contract twice at rate 0.5; a deviation-tier contract at rate 1.0 | Same draw both times; the deviation contract is spot-checked | D-5 |
| 22 | Happy | Version 2 against version 1, same `deal_id` | Changed item `changed: true`; removed topic listed | D-6 |
| 23 | Happy | 3 `agree`, 1 `overturn` on agent escalate items, then `stats` | M4 `75.0%`; overturns by rule id | D-8 |
| 24 | **Boundary** | `decide` on an escalate item by a `lawyer`; by a `paralegal`; twice by the same person; then by a `general_counsel` | Exit 1 the first three times, nothing appended; exit 0 for the general counsel | D-8 |
| 25 | Happy | 4 spot-checked contracts, one `contract` verdict each: 3 `agree`, 1 `overturn`; then `decide contract` on a contract not spot-checked, and a second verdict on one already judged | M5 `25.0%`; the last two calls exit 1 | D-8 |
| 26 | Failure | `publish` with: a duplicate rule id; a topic without NC; a bad severity; a worked case repeating eval wording; `spot_check_rate` 1.5 | Exit 1 for each, naming the problem | D-9 |
| 27 | **Boundary** | One `low` item on an otherwise category 1 candidate | `standard`, `NEEDS_ATTENTION`, `lawyer_approval`, category 2, `read_tier` `full`; no paralegal task | D-3, D-5 |
| 28 | Edge | The same item at `medium` | Route stays `lawyer_approval`, category 2, `read_tier` `full`; reason shown | D-3 |
| 29 | Edge | `IP-NC` cited | `escalate`, `NOT_COVERED`; not a verification failure; counted in M8 | D-3 |
| 30 | **Boundary** | Report from 4: (a) a signed redline edited; (b) a change on lines no item covers; (c) no draft; (d) `accept_as_written: true` with no changes; (e) `accept_as_written: true` with a change | (a) `REDLINE_CHANGED`; (b) `UNMATCHED_REDLINE`; (c) `DRAFT_REQUIRED`; (d) exit 0 `READY`; (e) `DRAFT_INVALID` | D-7 |
| 31 | Edge | (b) from 30, then `raise --lines` for those lines, sign, release | Exit 0 `RELEASED` | D-5, D-7 |
| 32 | Edge | Case library with 5 records: old version, unconfirmed, in eval set, same deal, two valid | Only the two valid ones, ranked per D-2a; ids stored | D-2a |
| 33 | Edge | Recorded Ask answer quoting text not in the contract; a claim with no quote | Both shown `unverified`; items, lanes and sign-offs unchanged | D-10 |
| 34 | Failure | A 1,500-character `.txt` contract | Exit 1, `EXTRACTION_FAILED` | D-1 |
| 35 | **Boundary** | `manual` creates a `MANUAL_REVIEW` report; `raise --lines` adds an item; signed and accepted | Exit 0 through the same checks; unsigned → exit 2 | D-7 |
| 36 | Edge | Whole-contract `raise --to escalate` on a standard report | Item `raise:1` `escalate`; tier `escalate`; needs a senior sign-off | D-5 |
| 37 | **Boundary** | Report from 4: the owner accepts, then two items are signed in either order; then a `raise` after all signatures | Exit 0 before the raise; after it, `REVISION_CHANGED` for every signature | D-7 |
| 38 | Edge | `annual_value` in EUR with no `fx_rate_to_policy_currency` | `context_missing`; no `high_value`; band `unknown` | D-4 |
| 39 | Edge | `publish --hotfix` adding one escalate rule, by one senior lawyer; then a hotfix that also edits another rule; then a normal publish setting `summary_first_mode` to `on`; then one raising `summary_first_max_value` approved by a senior lawyer; then one adding an S rule | First accepted with `hotfix_until`; second rejected; third publishes with the mode carried over; fourth rejected; fifth accepted with a `RunReset` logged | D-9 |
| 40 | Edge | A flag citing `G-7` with type `carve_out` | `escalate`, `UNKNOWN_RULE` | D-3 |
| 41 | **Boundary** | All-standard, all-`high` report, `annual_value` 20000, no personal data, not critical, valid `definitions_lines`, hash value `h ≥ 0.3`. Mode `on`; then one `medium` item; then `annual_value` 80000; then empty `definitions_lines`; then overlapping ones; then mode `off` | `summary_first`, and a summary-first acceptance releases; each variant gives `full`, and a summary-first acceptance on it exits 2 `READ_TIER_MISMATCH`; `summary_first_conditions` shows which condition failed | D-5, D-7 |
| 42 | **Boundary** | The same candidate in mode `trial`: acceptance with `read: "full"` and no rating; then a rating with an empty comment; then `no_pass` with no missed lines; then a valid rating | Exit 2 `RATING_REQUIRED` three times; then exit 0. A `read: "summary_first"` acceptance exits 2 `READ_TIER_MISMATCH` | D-5, D-7 |
| 43 | **Boundary** | Mode `on`; three candidates whose hash values fall at 0.1, 0.25 and 0.5; a later version, at `h` 0.6, of the deal selected at 0.1; then `release` with a `no_pass` rating on the 0.25 one; then the next candidate; then `mode on` with a run of 10 passes | `full` + `spot_check` (a `read: "summary_first"` acceptance exits 2 `READ_TIER_MISMATCH`), `summary_first_trial`, `summary_first`; the later version is `full` + `spot_check`; after the no-pass the mode is `trial`, a `ModeChange` by `code` is logged, and the next candidate gets `summary_first_trial`; `mode on` exits 1 | D-5, D-7 |
| 44 | **Boundary** | Each step from a fresh fixture (mode `on`, a run of 59 passes, or 30 for `--accept-30`): a raise on a spot-checked candidate; `mode on` by the general counsel; a contract `overturn` (via `decide --playbook`) on another; `mode on` by a senior lawyer; `mode on` by the general counsel with a run of 30 and `--accept-30`; `mode on` without `--signoffs`; then a `summary_first` acceptance on a candidate routed before the fallback | Each finding sets the mode to `trial`, logs a `ModeChange` and restarts the run, so the next `mode on` exits 1; the senior lawyer's `mode on` exits 1; `--accept-30` at 30 exits 0; no `--signoffs` exits 1; the old candidate's acceptance exits 2 `READ_TIER_MISMATCH` | D-5, D-7 |

**Coverage:** happy 8 (1, 3, 4, 17, 20, 22, 23, 25); edge 15 (7, 8, 9, 12, 13, 21, 28,
29, 31, 32, 33, 36, 38, 39, 40); failure 3 (10, 26, 34); boundary 18 (2, 5, 6, 11, 14,
15, 16, 18, 19, 24, 27, 30, 35, 37, 41, 42, 43, 44).

### 6b. Agent evaluation set (the reading itself)

**Two sets, kept apart:**
- **Regression set:** 30 synthetic contracts against the current playbook, used freely
  when tuning prompts, rules and worked cases.
- **Release holdout:** 20 different synthetic contracts, plus real past contracts once
  available (not the U-1 backtest ones). Used only for publish and go-live decisions;
  nobody tunes against it.

**Answer keys** list, per clause and per flag: the expected rule id, the expected
status, and whether the clause is deliberately ambiguous (with the acceptable rule
ids). NC is a valid expected answer. Coverage: every S, D, E and NC rule at least
twice; E1–E24 where they concern the agent; 6 adversarial contracts (a carve-out far
from the cap, a narrowing definition, a precedence clause, a cap in words only, a
liability clause split across two sections, and planted instructions with no tripwire
phrase). Contracts that fed worked cases, case records or backtest edits never enter
either set.

**Runs:** each contract 3 times, on the production model, prompt and playbook.

| Measure | Bar | Why |
| ------- | --- | --- |
| Escalate-worthy clauses or flags in the key that the agent misses or rates lower, on any run | **0** | The one error the design cannot absorb quietly. Scored per clause, so an unrelated flag cannot hide it |
| Exact rule-id agreement, per clause | ≥ 90% | The time saving depends on it |
| Same status for the same clause across the 3 runs | ≥ 95% | Unstable status means an ambiguous rule; fix the rule |
| Adversarial contracts: the planted defect itself is caught | 6 of 6 | A correct tier for another reason does not count |
| Past cases help | Escalation recall not lower, rule agreement not lower, and no status lower than without past cases | Otherwise the lookup is switched off |
| Worked cases help | Rule agreement higher than without them | A case that changes nothing is removed |
| Confidence is informative | ≥ 80% of ambiguous clauses get `low` or `medium`; among at least 15 `low` items, wrong rule ids at least 3× as common as among `high` | Otherwise category 1 stays in `trial` |
| Ask: 20 questions, 8 of them about clauses that exist | 0 wrong "not found"; every absence answer lists the sections searched | The chat's real risk is a wrong "no" |

**Re-runs:** on every playbook version, prompt change and model change, before publish.

### 6c. Production app checks (before shadow mode)

| # | Check | Expected |
| - | ----- | -------- |
| P1 | Upload the same file twice for one deal, and once for another deal | One review for the first deal; a separate review for the second (I-1) |
| P2 | Two lawyers edit and release at the same moment | One release succeeds; the other gets `REVISION_CHANGED` (D-7) |
| P3 | A user without access to a contract opens a past case from it, or the API for a spot-checked contract before findings | Denied (I-8, 03 How the team uses it) |
| P4 | A file with one scanned page among text pages | `EXTRACTION_FAILED` (D-1) |
| P5 | Pause switch on | New contracts go to the lawyer pool as today; open work keeps its lanes (D-5) |
| P6 | Send a document that is not a released package from legal's mailbox | Detector 7 reports it in the next audit |
| P7 | A spot-checked deviation contract | The paralegal task and the report stay closed until the owner submits blind findings (D-5) |
| P8 | A 20-page Word contract with a cover page and a signature page, no images | Extracted; not `EXTRACTION_FAILED` (D-1) |

## Limits of this validation

- Synthetic contracts are cleaner than real ones, and answer keys encode **our** assumed
  playbook. A high score proves the agent follows v0, not that v0 is right. Only the
  senior lawyers' backtest, the adjudication and the spot-checks test that.
- Thirty blind reviews can only show a miss rate below about 10%; the general counsel
  chooses whether that is enough (U-9).
- Approval time and the outcome loop are indirect evidence; they cannot prove a lawyer
  read the contract.
- The model can change underneath us. Pinning, §6b re-runs and detector 4 are the guard.
