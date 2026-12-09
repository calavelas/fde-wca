# Scenario 2 Spec: Vendor Contract Clause Review

**Module:** 1 · **Scenario:** 2 · **Status:** draft, not built

The one spec for this module. Every section links to the detailed file in
[docs/](docs/), which holds the full rules, numbers and tests.

## 1. Problem

A legal team of 4 lawyers and 1 paralegal reviews ~300 inbound vendor contracts a
quarter (15–40 pages) against a negotiation playbook. About 70% are standard, 20% have
negotiable deviations the paralegal can redline, and 10% must go to a senior lawyer.
Each takes ~90 minutes, yet procurement waits 4–6 business days.

**Hard rule (general counsel):** no counteroffer leaves legal without a named lawyer's
sign-off on the specific clauses being negotiated.

**Our hypothesis:** the delay is mostly waiting, not reading (450 hours a quarter is ~7
hours per person per week). The line between "negotiable" and "escalate" lives in the
senior lawyers' heads, so people escalate when unsure, often after a full read.
Contracts queue twice and pile up at the senior lawyers. The same vagueness lets risky
clauses through. To be confirmed by measuring 50 recent contracts (U-2).

Detail: [01-problem-and-metrics.md](docs/01-problem-and-metrics.md)

## 2. Solution in one paragraph

Senior lawyers write the line down as a **playbook**: for each of seven topics, rules
for standard, fallback (negotiate) and escalate, plus "not covered" (escalate) and
worked cases. It starts incomplete and grows weekly. **One AI call** reads the whole
contract against the playbook (playbook in the cached system prompt, contract in
context, no RAG) and returns schema-checked JSON: every clause with its rule id,
verdict, exact quote, line range and confidence. **Code** checks every quote, routes
the contract into one of four categories, and enforces the sign-off rule at the only
exit from legal. **A lawyer reads and signs every contract; the AI never decides.**

Draft rules: [playbook-v0.md](docs/playbook-v0.md) · flow on one page:
[flow-diagram.html](docs/flow-diagram.html)

## 3. Four categories

The contract takes its most severe item. Category 1 vs 2 is decided by deal facts and
confidence; 2 vs 3 vs 4 is decided by the playbook.

| # | Category | When | Who reads |
| - | -------- | ---- | --------- |
| 1 | **Summary read** | Every topic standard at high confidence, small deal, no personal data, not critical, no flags, valid definitions | One lawyer reads the summary, every item, the definitions and the cited clauses |
| 2 | **Full read** | Every topic standard, but fails any category 1 condition (including low or medium confidence) | One lawyer reads in full |
| 3 | **Team review** | A fallback (D) rule or a G-7 flag; nothing escalated | Paralegal drafts the flagged clauses; owner lawyer reads in full and signs each change |
| 4 | **Senior review** | An escalate (E) rule, "not covered" (NC), a G-1…6 flag or a failed check | Owner lawyer reads in full; a senior lawyer decides and signs each escalated item |

- **Escalation flag, every category:** a lawyer or spot-checker who finds more raises
  an item or the contract with a required comment. It is logged, kept in the case
  library and reviewed at the weekly clinic. Nobody can lower a status.
- **Blind spot-checks:** 10% of categories 2–3 and 20% of category 1 candidates are read
  in full before the report opens. A spot-check always wins over a summary read.
- **Category 1 is earned, not assumed.** In shadow mode every candidate gets a summary
  read, then a full read, then **pass or no pass with a comment**. It switches on only
  after 59 passes in a row (the general counsel may accept 30), and only the general
  counsel can switch it on. Live: 20% spot-checked, 10% keep being rated, 70% summary
  read. Any no pass or spot-check finding sends it back to the trial automatically and
  restarts the count.

Detail: [02-delegation-analysis.md](docs/02-delegation-analysis.md),
[03-agent-specification.md](docs/03-agent-specification.md) D-5

## 4. Who does what

| Part | Owner | Why |
| ---- | ----- | --- |
| Intake, extraction, quote checks, routing, release gate | Code | Fixed rules; code can raise a status, never lower one |
| Read the contract against the playbook; follow-up chat | AI | Its only autonomous effect is routing: who looks first, never what is accepted or sent |
| Accept a contract | Lawyer | Their name is on it |
| Draft changes | Paralegal; a lawyer signs | The general counsel's rule |
| Decide escalated items | Senior lawyer | Accountability cannot be delegated to a system |
| Write and change the playbook | Senior lawyers, second approver | Deciding what is risky is the core legal judgment |
| Send the reply | A person, outside the system | The AI never contacts a vendor |

Detail: [02-delegation-analysis.md](docs/02-delegation-analysis.md)

## 5. How the agent works

| Rule | What it does |
| ---- | ------------ |
| D-1 Extraction | PDF or Word to line-numbered text; scans and failures go to a lawyer as a manual review through the same gate |
| D-2 Review | One call to `claude-opus-5-5` with structured output; the playbook is the cached system prompt. D-2a: code adds up to 3 confirmed past cases by tag (vendor, contract type, value band) |
| D-3 Verification | Every quote must be in the contract, every topic answered, every rule id valid; any failure escalates that item |
| D-4 Code checks | Hidden characters, tripwire phrases, deal value and missing deal facts |
| D-5 Routing | Category, one owner lawyer, parallel item tasks, spot-check draw by contract hash, raises, category 1 mode, pause switch |
| D-6 Second round | A vendor's new version is a new review, with changed items marked |
| D-7 Release gate | Releases one locked package only when the right roles signed every item for this exact contract, playbook and revision, and the signed wording equals the sent wording |
| D-8 Log and metrics | Verdicts, raises, ratings and case records; one effective verdict per item |
| D-9 Playbook publish | Needs a second approver and a passing evaluation run; a single senior lawyer may hotfix a new escalate rule, which lapses after 10 business days unless approved |
| D-10 Ask | Follow-up chat on the reviewed contract, reusing the cached prefix; answers quote the contract and change nothing |

**States:** RECEIVED → EXTRACTED → REVIEWED → awaiting acceptance, full review or
sign-off → RELEASED, plus MANUAL_REVIEW, STALE (playbook recalled), SUPERSEDED and
WITHDRAWN. Every transition is logged; the log is the audit trail and the SLA clock.

**Data kept for reuse:** each report stores every item (topic, rule, verdict, quote,
lines, confidence), the deal facts and the category; the case library tags past
contracts by vendor, type, value band, topics and rules hit. Formats, hashes, CLI and
messages: [03a-data-contracts.md](docs/03a-data-contracts.md).

**Integrations (all assumed):** intake, extraction, Claude API, procurement deal form,
single sign-on with role groups, task queue, playbook store, case library (I-1…I-8).

Detail: [03-agent-specification.md](docs/03-agent-specification.md)

## 6. Success measures

| # | Measure | Target |
| - | ------- | ------ |
| M1 | Turnaround, categories 1–2 | 80th percentile ≤ 1 business day |
| M2 | Turnaround, category 3 | 80th percentile ≤ 2 business days |
| M3 | Senior-lawyer wait | median halved |
| M4 | Escalation precision (agent escalations a senior judged needed) | ≥ 80% |
| M5 | Miss rate on blind spot-checks | no worse than today's baseline |
| M6 | Replies sent without a valid release | 0 |
| M7 | Legal-team hours a quarter | ≤ 340; ≤ 320 once category 1 is on |
| M8 | "Not covered" rate per topic | ≤ 10% |

M5 wins any conflict with M4: a missed clause is legal exposure, an extra escalation is
only a delay.

## 7. Economics

| | Hours a quarter |
| - | --------------- |
| Today | ~450 |
| With the agent (guided read 60 min, summary read 20 min, assumed) | ~305 |
| Saved | ~145 (32%) |

- **Category 1's size is unknown:** if none to half of standard deals qualify, the
  saving is ~113–152 hours. It probably switches on some weeks after go-live, so the
  first live quarter saves nearer 113–130.
- **Cost:** model spend under ~$1,100 a quarter; build ~10–14 engineer-weeks plus ~0.2
  FTE to run; one-off legal time before go-live ~170 hours.
- **Honest payback:** the saved hours (~$22k a quarter) cover running it, not building
  it. The case rests on turnaround and fewer missed risks. If the written playbook
  alone fixes turnaround, we stop there.

Detail: [01-problem-and-metrics.md](docs/01-problem-and-metrics.md)

## 8. Validation and rollout

**Rollout:**
1. **Step 0, playbook only (4 weeks):** no AI; measure turnaround.
2. **Shadow mode (~10 weeks):** the AI reviews every contract while lawyers work as
   today; weekly 1-hour clinic turns misses and "not covered" into rules; blind
   two-way adjudication; miss sample of 30; category 1 ratings.
3. **Go-live** only with zero confirmed misses, M4 ≥ 80% and M8 ≤ 10% for every topic.
   A pause switch returns to manual routing at any time.

**Tests:** edge cases E1–E24, failure modes F1–F11, seven quiet-failure detectors (blind
spot-checks, outcome loop, approval time, drift, overrides and calibration, raises and
miss reports, outbound audit),
44 deterministic build checks, and a regression set and holdout for the AI.

Detail: [04-validation-design.md](docs/04-validation-design.md)

## 9. Assumptions and open questions

The biggest assumptions, each with what breaks and who confirms it:

| # | Assumption | Confirm with |
| - | ---------- | ------------ |
| U-1 | Senior lawyers can write the playbook; v0 is our guess | Senior lawyers, two sessions |
| U-2 | The delay is inside legal | Timestamps on 50 recent contracts |
| U-3 | Four categories, and how many deals qualify for category 1 | General counsel |
| U-4 | Contracts may be sent to an external AI model | General counsel, information security (week 1) |
| U-6 | Number of senior lawyers and their capacity | General counsel |
| U-9 | Today's miss rate on risky clauses | Blind audit of 30 contracts |
| U-10 | A guided read takes 60 minutes, a summary read 20 | Time log and pilot |

All eleven, with client questions:
[05-assumptions-and-unknowns.md](docs/05-assumptions-and-unknowns.md)

## 10. Out of scope

Drafting counter-language, negotiating with vendors, vendor markups of the company's
own template, and any message to a vendor. A person always sends the reply.
