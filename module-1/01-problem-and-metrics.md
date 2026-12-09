# Problem Statement and Success Metrics (Scenario 2)

**Scenario:** Module 1 pool, Scenario 2 (Vendor Contract Clause Review)
**Status:** draft 4

Part 1 of 5. Boundary reasoning is in [02](02-delegation-analysis.md), the agent spec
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

**Design choice (U-3):** we recommend that a lawyer reads every contract in full. This
is our recommendation, pending the general counsel's confirmation; the brief only
requires sign-off on counteroffers. The one exception is a summary-first read for
small, clean contracts (low annual value, no personal data, not critical, every topic
standard at high confidence; 02 and U-3). It runs from launch in trial mode, where
lawyers still read in full and rate it, and switches on only after enough clean ratings
(04 §5). It is not counted in the figures below; once on, if 40% of standard contracts
qualify it adds about 35 hours a quarter.

**Assumption A-10:** a read guided by the summary, the rule-checked items and the
flags takes **60 minutes** of total team effort instead of 90. It is measured in the
guided-read pilot ([04](04-validation-design.md) §5), not assumed into go-live.

### Recurring hours per quarter

| Line | Hours | How |
| ---- | ----- | --- |
| Guided reads, all lanes (300 × 60 min) | 300 | A-10 |
| Blind spot-checks: 10% of standard and deviation contracts (27 × 30 extra min) | 13.5 | D-5 |
| Weekly playbook clinic, senior lawyer (13 × 1 h) | 13 | 04 §5; continues after go-live |
| Case records: 90 non-standard contracts × 5 min, plus selective senior confirmation | 8 | D-8 |
| Escalation verdicts: ~60 escalated items × 2 min | 2 | D-8 |
| **Total with the agent** | **~337** | |
| **Today** | **450** | 300 × 90 min |
| **Saving** | **~113 (25%)** | about 23 minutes per contract |

Playbook updates no longer force re-sign-offs (in-flight reviews finish on their
version, D-7), so they add no hours. Second rounds are inside both the 90 and the 60
minutes, because both are averages per contract; the time log (below) checks it.

### Weekly load by role (13-week quarter, about 23 contracts a week)

| Role | Load per week | Notes |
| ---- | ------------- | ----- |
| Lawyers (non-senior, assume 3) | Own and read ~21 contracts (~18 h, deviation sign-offs included) + ~2 spot-checks (~1 h extra) ≈ **19 h**, ~6.5 h each | Escalated contracts may be owned by a senior |
| Paralegal | ~5 redline sets ≈ **2–3 h** | Inside the 60 minutes per contract |
| Senior lawyer (assume 1) | ~2.3 escalated contracts (~2.3 h) + 1 h clinic + ~0.5 h verdicts and case confirmations ≈ **4 h** | U-6: with one senior, this is the binding constraint |
| Procurement | ~23 intake forms × 2 min ≈ **0.8 h** | Outside legal |

### One-off time before go-live

| Work | Who | Hours |
| ---- | --- | ----- |
| Two playbook sessions (U-1) | Senior lawyers | ~3 each |
| Backtest adjudication, 25 contracts × 20 min | Senior lawyer | ~8 |
| Baseline miss audit, 30 contracts × 90 min (U-9) | Any lawyer who did not accept the contract originally | ~45 |
| Shadow mode, ~10 weeks: clinic 1 h + up to 10 disagreement adjudications × 20 min a week | Senior lawyer | ~43 |
| Shadow miss sample, 30 contracts × 90 min | Any lawyer, blind | ~45 |
| Guided-read pilot, 2 weeks | Two lawyers | inside their normal reads |
| **Total** | | **~55–60 senior hours, ~90 lawyer hours** |

With one senior lawyer, shadow adjudication is capped at 5 a week and shadow mode runs
longer; the gate (04 §5) sets the length, not the calendar.

### Build and running cost

- **Model spend:** reviews ~$180–300 a quarter; each publish runs both evaluation sets
  (150 calls, ~$70–115), capped by a $600-a-quarter evaluation budget, so at most about
  six publishes a quarter outside hotfixes; Ask ~$180. **Under about $1,100 a quarter.**
- **Build (A-11):** about 10–14 engineer-weeks for the web app, extraction, single
  sign-on, tasks, the release package and the dashboards, plus about 0.2 FTE to run and
  tune it.
- **Payback: the hours alone do not pay for it.** ~113 hours a quarter is about $17k a
  quarter at an assumed loaded rate of $150 an hour (A-11). Running it (0.2 FTE at the
  build rate, ~$13k a quarter, plus ~$1k of model spend) takes almost all of that, and
  the one-off legal time before go-live (~150 hours, ~$22k) is extra. **The case rests
  on turnaround** (M1–M3) and on fewer missed risks, which U-2 and U-9 must size before
  the build is approved. If they cannot be sized, step 0 (playbook only) is the
  recommended scope.
- **Cheapest option first.** Rollout step 0 is the written playbook with no agent, for 4
  weeks ([04](04-validation-design.md) §5). If that alone meets M1–M3, we stop there and
  build only the lightweight parts.

## Success metrics (two quarters after live routing, against re-measured baselines)

| # | Metric | Baseline | Target | Exact definition |
| - | ------ | -------- | ------ | ---------------- |
| M1 | Turnaround, standard contracts | 4–6 business days (given) | 80th percentile ≤ 1 business day | Business days from RECEIVED to the first RELEASED of the first round, for contracts whose final lane was `lawyer_approval` |
| M2 | Turnaround, negotiable contracts | 4–6 business days (given) | 80th percentile ≤ 2 business days | Same clock, final lane `team_review`; time waiting for the vendor is outside it, because each vendor round is a new review |
| M3 | Senior-lawyer wait | from U-2 | median halved | Business hours from an `escalate` task's creation to its senior sign-off |
| M4 | Escalation precision | none (new) | ≥ 80% | Of `escalate` items raised **by the agent** (E-rules and escalate G-flags, not NC) that a senior lawyer judged, the share judged "needed senior attention". Code-raised items and NC items are tracked separately |
| M5 | Miss rate | from U-9 | no worse than baseline, with the bound stated | Spot-checked contracts (standard and deviation lanes) whose blind reviewer recorded `overturn` (a clause needed a higher lane than the agent gave), ÷ all spot-checked contracts with a verdict. A downward disagreement is not a miss |
| M6 | Replies sent without a valid release | 0 by rule, not enforced | 0 | Monthly audit: documents sent from legal's mailbox and contract system with no matching `package_sha256` (04 §4, detector 7) |
| M7 | Legal-team hours per quarter | ~450 (derived) | ≤ 340 | Time log, same method as the baseline |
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
