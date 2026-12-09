# Problem Statement and Success Metrics (Scenario 2)

Detailed part 1 of 5. The summary of the whole design is the spec,
[scenario-02-specs.md](../scenario-02-specs.md).

Boundary reasoning is in [02](02-delegation-analysis.md), the agent spec
in [03](03-agent-specification.md), the checks in [04](04-validation-design.md) and the
open questions in [05](05-assumptions-and-unknowns.md).

## The case in plain terms

The company buys software and services from outside vendors. Each vendor sends its own
contract, written in its own favour. Before anyone signs, the legal team checks the
contract against a negotiation playbook. Then it either accepts the contract, or sends
back a **counteroffer**: "we will sign if you change these terms."

Procurement wants contracts back quickly. The general counsel wants control. Legal sits
between them.

## What the client told us

| Fact | Value | Source |
| ---- | ----- | ------ |
| Team | 4 lawyers, 1 paralegal | given |
| Volume | ~300 inbound vendor contracts per quarter | given |
| Length | 15–40 pages per contract | given |
| Playbook topics | liability cap, data processing addendum, termination, IP ownership, SLA, governing law, indemnity | given |
| Mix | 70% standard, 20% negotiable (paralegal redlines), 10% escalated to a senior lawyer | given |
| Effort | 90 minutes of review per contract. We read this as the **average total legal-team effort per contract**, paralegal included (A-10) | given |
| Turnaround | 4–6 business days; procurement calls it "unworkable" | given |
| Hard rule | No counteroffer leaves legal without a named lawyer's sign-off on the specific clauses being negotiated | given |

## What the numbers say

- 300 contracts × 90 minutes ≈ **450 hours of review per quarter**.
- Over 13 weeks and 5 people, that is about **7 hours per person per week**.
- One contract is 90 minutes of work but waits 4–6 business days.

**Conclusion:** the delay is mostly **waiting**, not reading. Making the reading faster
will not on its own fix turnaround. Something in the flow makes contracts sit.

## Problem statement

> Inbound vendor contracts wait 4–6 business days in legal although each needs about
> 90 minutes of work. We believe the main cause is that the line between "negotiable"
> and "escalate" is not written down. It lives in the senior lawyers' heads. The team
> escalates when unsure, often only after a full read, so contracts queue twice and pile
> up at the senior lawyers. The same vagueness lets risky clauses through when someone
> guesses wrong. Any fix must keep the general counsel's rule intact: a named lawyer
> signs every clause being negotiated.

This is a **hypothesis**. What supports it, and what does not yet:

| Supports it | Doesn't add up yet |
| ----------- | ------------------ |
| Hands-on work is small; turnaround is long | 10% escalation is only 2–3 contracts a week. That is a bottleneck only if actual escalations are higher, there is one senior lawyer, or escalation happens late |
| The playbook lists topics, not thresholds ("liability cap" says nothing about which cap is acceptable) | Unclear rules cause two failures: over-escalation (slow) and under-escalation (risk). The second is less visible and is what the GC fears |
| Every lane ends at a lawyer, and the riskiest lane ends at the scarcest person | The delay could also sit in procurement or in negotiation rounds with the vendor |

## Who feels the problem

| Role | Pain today |
| ---- | ---------- |
| Procurement | Waits 4–6 days per contract with no view of where it is |
| Paralegal | Redlines the 20%, then waits for a lawyer to sign |
| Lawyers | Spend 90 minutes on every contract, including the 70% that turn out standard |
| Senior lawyer(s) | Receive escalations without a clear test of what should reach them |
| General counsel | Carries the risk of a bad clause getting through, and of the sign-off rule being bypassed under time pressure |

## Desired outcome

Standard contracts come back within a day, negotiable ones within two, and senior
lawyers see only the contracts that truly need them. The sign-off rule is enforced by
the system, not by habit.

## Rough impact

Estimates for discussion, not commitments. Every figure uses the brief's mix and our
assumptions, which [05](05-assumptions-and-unknowns.md) registers.

**Design choice (U-3): four categories, and a lawyer reads every contract.** The time
saving comes from matching the depth of the read to the risk, never from skipping the
lawyer:

| # | Category | Who reads, how | Share (assumed) |
| - | -------- | -------------- | --------------- |
| 1 | **Summary read**: matches the playbook, small deal, clearly no deviation | One lawyer reads the summary, every item, the definitions and the cited clauses, and accepts | ~20% summary read, plus ~8% candidates spot-checked or rated (together 40% of the standard 70%, U-3) |
| 2 | **Full read**: matches the playbook, worth checking (fails any category 1 condition: larger deal, personal data, critical service, or not every item at high confidence) | One lawyer reads the full contract, guided by the report, and accepts | ~42% |
| 3 | **Team review**: negotiable deviations | Two or more people: the paralegal drafts changes on the flagged clauses only, the owner lawyer reads in full and signs each one | ~20% |
| 4 | **Senior review**: escalated clauses | The owner lawyer reads in full; a senior lawyer decides and signs only the escalated items, from their quotes and context | ~10% |

The exact tests are in 03 D-5. Category 1 is earned in shadow mode: lawyers rate the
summary read on every candidate while still reading in full, and it goes live only
after 59 passes in a row (04 §5). This is our recommendation, pending the general
counsel's confirmation; the brief only requires sign-off on counteroffers.

**Assumption A-10:** a full read guided by the summary, the rule-checked items and the
flags takes **60 minutes** of total team effort instead of 90, and a summary read takes
**20 minutes**. Both are measured before go-live (the guided-read pilot and the logged
shadow ratings, [04](04-validation-design.md) §5), not assumed into it.

### Recurring hours per quarter

| Line | Hours | How |
| ---- | ----- | --- |
| Category 1 candidates, summary step (84 × 20 min; full reads for spot-checks and ratings are added below) | 28 | A-10, U-3 |
| Guided full reads, categories 2–4 (216 × 60 min) | 216 | A-10 |
| Blind spot-checks, categories 2–3: 10% (19 × 30 extra min) | 9.5 | D-5 |
| Blind spot-checks, category 1: 20% (17 × 70 extra min, a full read instead of a summary read) | 20 | D-5 |
| Continued ratings, category 1: 10% still read in full after the summary read (8 × 70 min) | 9 | D-5 |
| Weekly playbook clinic, senior lawyer (13 × 1 h) | 13 | 04 §5; continues after go-live |
| Case records: 90 non-standard contracts × 5 min, plus selective senior confirmation | 8 | D-8 |
| Escalation verdicts: ~60 escalated items × 2 min | 2 | D-8 |
| **Total with the agent** | **~305** | |
| **Today** | **450** | 300 × 90 min |
| **Saving** | **~145 (32%)** | about 29 minutes per contract |

Where the saving comes from: guided reads ~113 hours, category 1 another ~31 hours net
of its extra spot-checks and ratings (about 22 minutes net per candidate).

**The size of category 1 is unknown (U-3).** We assume 40% of standard contracts
qualify; it could be anywhere from none to half or more. Shadow mode measures it,
because code records which conditions every standard contract met:

| Share of standard contracts that qualify | Candidates a quarter | Category 1 saving | Total saving |
| ---------------------------------------- | -------------------- | ----------------- | ------------ |
| 0% | 0 | 0 | ~113 h (25%) |
| 20% | 42 | ~15 h | ~129 h (29%) |
| 40% (assumed) | 84 | ~31 h | ~145 h (32%) |
| 50% | 105 | ~39 h | ~152 h (34%) |

A bigger share also earns the 59 passes sooner (~8 candidates a week at 50%). Category 1 most likely goes live some weeks after go-live (04
§5), so the first live quarter sits nearer 113–130 hours; ~145 is the steady state.
Raising the category 1 value limit later, on evidence, is the main lever for more.

Playbook updates no longer force re-sign-offs (in-flight reviews finish on their
version, D-7), so they add no hours. Second rounds are inside both the 90 and the 60
minutes, because both are averages per contract; the time log (below) checks it.

### Weekly load by role (13-week quarter, about 23 contracts a week)

| Role | Load per week | Notes |
| ---- | ------------- | ----- |
| Lawyers (non-senior, assume 3) | Own all ~23 contracts: ~4.5 summary reads (~1.5 h) + ~18.5 full reads, ~2 of them spot-checked or rated candidates, category 4 included (~15 h, deviation sign-offs included) + spot-checks and ratings (~2.5 h) ≈ **19.5 h**, ~6.5 h each | A senior lawyer may also own contracts |
| Paralegal | ~5 redline sets ≈ **2–3 h** | Inside the 60 minutes per contract |
| Senior lawyer (assume 1) | Escalated items on ~2.3 contracts, decided from quotes and context (~1.2 h) + 1 h clinic + ~0.5 h verdicts and case confirmations ≈ **2.7 h** | U-6: with one senior, this is still the binding constraint on wait time |
| Procurement | ~23 intake forms × 2 min ≈ **0.8 h** | Outside legal |

### One-off time before go-live

| Work | Who | Hours |
| ---- | --- | ----- |
| Two playbook sessions (U-1) | Senior lawyers | ~3 each |
| Backtest adjudication, 25 contracts × 20 min | Senior lawyer | ~8 |
| Baseline miss audit, 30 contracts × 90 min (U-9) | Any lawyer who did not accept the contract originally | ~45 |
| Shadow mode, ~10 weeks: clinic 1 h + up to 10 disagreement adjudications × 20 min a week | Senior lawyer | ~43 |
| Shadow miss sample, 30 contracts × 90 min | Any lawyer, blind | ~45 |
| Summary-read ratings, ~65 candidates × 20 min (the summary step; the full read is normal work) | Any lawyer, in shadow mode | ~22 |
| Guided-read pilot, 2 weeks | Two lawyers | inside their normal reads |
| **Total** | | **~55–60 senior hours, ~110 lawyer hours** |

With one senior lawyer, shadow adjudication is capped at 5 a week and shadow mode runs
longer; the gate (04 §5) sets the length, not the calendar.

### Build and running cost

- **Model spend:** reviews ~$180–300 a quarter; each publish runs both evaluation sets
  (150 calls, ~$70–115), capped by a $600-a-quarter evaluation budget, so at most about
  six publishes a quarter outside hotfixes; Ask ~$180. **Under about $1,100 a quarter.**
- **Build (A-11):** about 10–14 engineer-weeks for the web app, extraction, single
  sign-on, tasks, the release package and the dashboards, plus about 0.2 FTE to run and
  tune it.
- **Payback: the hours cover running it, not building it.** ~145 hours a quarter is
  about $22k a quarter at an assumed loaded rate of $150 an hour (A-11). Running it
  (0.2 FTE at the build rate, ~$13k a quarter, plus ~$1k of model spend) leaves about
  $8k a quarter, which repays the one-off legal time before go-live (~170 hours, ~$25k)
  in about three quarters but not the build. **The case still rests on turnaround**
  (M1–M3) and on fewer missed risks, which U-2 and U-9 must size before the build is
  approved. If they cannot be sized, step 0 (playbook only) is the
  recommended scope.
- **Cheapest option first.** Rollout step 0 is the written playbook with no agent, for 4
  weeks ([04](04-validation-design.md) §5). If that alone meets M1–M3, we stop there and
  build only the lightweight parts.

## Success metrics (two quarters after live routing, against re-measured baselines)

| # | Metric | Baseline | Target | Exact definition |
| - | ------ | -------- | ------ | ---------------- |
| M1 | Turnaround, standard contracts | 4–6 business days (given) | 80th percentile ≤ 1 business day | Business days from RECEIVED to the first RELEASED of the first round, for contracts whose final category was 1 or 2 (lane `lawyer_approval`) |
| M2 | Turnaround, negotiable contracts | 4–6 business days (given) | 80th percentile ≤ 2 business days | Same clock, final category 3 (lane `team_review`); time waiting for the vendor is outside it, because each vendor round is a new review |
| M3 | Senior-lawyer wait | from U-2 | median halved | Business hours from an `escalate` task's creation to its senior sign-off |
| M4 | Escalation precision | none (new) | ≥ 80% | Of `escalate` items raised **by the agent** (E-rules and escalate G-flags, not NC) that a senior lawyer judged, the share judged "needed senior attention". Code-raised items and NC items are tracked separately |
| M5 | Miss rate | from U-9 | no worse than baseline, with the bound stated | Spot-checked contracts (categories 2–3, including spot-checked category 1 candidates) whose blind reviewer recorded `overturn` (a clause needed a higher lane than the agent gave), ÷ all spot-checked contracts with a verdict. A downward disagreement is not a miss |
| M6 | Replies sent without a valid release | 0 by rule, not enforced | 0 | Monthly audit: documents sent from legal's mailbox and contract system with no matching `package_sha256` (04 §4, detector 7) |
| M7 | Legal-team hours per quarter | ~450 (derived) | ≤ 340; ≤ 320 once category 1 is on | Time log, same method as the baseline |
| M8 | "Not covered" rate | none (new) | ≤ 10% for every required topic, over 4 weeks | Per required topic, over reviewed contracts: (clauses citing `<topic>-NC` + `<topic>:unchecked` items) ÷ (all clauses returned for the topic + unchecked items). A topic with no clauses in the window is not measured and does not block. Expected to fall during shadow mode |

M4 and M5 pull against each other: pushing precision up too hard raises the miss rate.
M5 wins any conflict, because a missed clause is a legal exposure and an extra
escalation is only a delay.

**M8 is the learning metric.** The playbook starts incomplete, so many clauses escalate
as "not covered" at first. As senior lawyers add rules and worked cases from those
escalations, M8 falls, and escalations fall with it.

**Deliberately excluded:** "% of contracts accepted with no lawyer". Under our
recommendation a lawyer accepts every contract (U-3), so this is not a goal.

## How each baseline is re-measured before targets are agreed

- **M1, M2, M3:** timestamps for a sample of 50 recent contracts from email or the
  contract system (U-2), with vendor waiting separated out.
- **M4, M8:** new measures; shadow mode gives the first figures. 80% and 10% are our
  proposals.
- **M5:** the U-9 baseline audit, with the same blind method as the spot-checks.
- **M7:** a one-week time log of legal-team effort per contract during the build. The
  guided-read pilot then measures the 60 minutes (A-10).

If a re-measured baseline differs from the figure above by more than 20% of that
figure, its target is renegotiated before go-live. A baseline marked "from U-2" or "from
U-9" has its target set only after it is measured.

## Scope

**In scope:** inbound vendor contracts on the vendor's own paper; the seven playbook
topics; triage, routing, sign-off enforcement and decision tracking.

**Out of scope:** drafting counter-language, negotiating with vendors, contracts where
the vendor marks up the company's own template, and any message to a vendor. A person
always sends the reply.
