# Assumptions and Unknowns (Scenario 2)

Detailed part 5 of 5. The summary of the whole design is the spec,
[scenario-02-specs.md](../scenario-02-specs.md).

Every assumption [03](03-agent-specification.md) and [01](01-problem-and-metrics.md)
mark (A-1…A-11) is registered here.

**Format of each item:**
- the question;
- why the design depends on it;
- what breaks if it is wrong, sized where possible;
- how to validate it, and with whom.

A rough unit for sizing: the design saves about **29 minutes of legal-team time per
contract** (~145 hours over ~300 contracts a quarter, [01](01-problem-and-metrics.md)),
plus the turnaround gain, which U-2 sizes.

**Tags:**
- **[Flagged]:** blocks a design decision.
- **[Assumed]:** we proceed on it and validate in shadow mode.

---

**U-1. What is the playbook, really, and how do we get it out of the senior lawyers?** *(A-1)*

The brief names seven topics and no positions: "liability cap" says nothing about which
cap is acceptable. This is the central ambiguity of the scenario. The agent reviews
against whatever playbook it is given, so the **framework** (topics, three positions,
rule ids, G-rules) is fixed now, and the **content** is our assumption:
[playbook-v0.md](playbook-v0.md), with every rule marked `ASSUMED`.

*If wrong:*
- If v0 is close, the senior lawyers correct it in a few hours.
- If their real line depends on things v0 ignores (deal size, data type, vendor
  criticality), topics need conditions, the deal context needs more fields, and §6b's
  answer keys are rewritten.
- If they cannot state a line at all for some topic, every contract containing it
  escalates. For indemnity or IP that is nearly every contract (~270 a quarter), which
  would flood the senior lawyers. So go-live waits for that topic: routing stays in
  shadow until every required topic meets M8 (04 §5).
- Until it is confirmed, the agent applies **our** judgment of risk, not theirs. This is
  why nothing goes live on v0.

*Validate (the extraction process):*
1. **Strawman.** Send v0 ahead of the session. Correcting a draft is faster than writing
   from a blank page.
2. **Two 90-minute sessions** with the senior lawyers. Each brings 3–5 contracts that
   went wrong or nearly did; these become the first worked cases
   ([playbook-v0.md](playbook-v0.md)). Priority-1 topics go first (liability
   cap, indemnity, data processing). Each rule is marked confirm, change or delete, and
   each "what else do you check" answer becomes a rule or a G-7 example.
3. **Backtest.** Run the agent on 20–30 past contracts the senior lawyers already
   decided. Every disagreement is either a rule edit or an agent error. These contracts
   go into the development set; §6b scores fresh contracts for the same traps.
4. **Sign-off.** The general counsel approves v1, which must cover at least the
   priority-1 topics.
5. **Weekly clinic.** In shadow mode, a senior lawyer spends an hour a week turning
   recurring "not covered" and overturned items into rules and worked cases (04 §5).
   Every change goes through the Playbook screen with a named approver (I-7).

**The playbook is never finished on day 1.** If it could be, the problem would not
exist. The design expects to start incomplete: uncovered wording escalates as
`<topic>-NC`, safely, in shadow mode, and the "not covered" rate (M8) shows the
playbook growing.

**[Flagged: v1 with priority-1 topics blocks shadow mode; v0 is enough to build and
test against]**

**U-2. Where do contracts actually wait during the 4–6 days?**

Our problem statement blames the senior-lawyer queue and the double queue caused by
late escalation. That is an inference from the arithmetic (90 minutes of work, 4–6 days
elapsed), not something the client said.

*If wrong:* routing faster in legal will not move M1 and M2. That happens if the days
sit in procurement handoffs or in negotiation rounds with the vendor. The hours saving
(M7) survives, but the headline turnaround promise does not.

*Validate:* pull timestamps for the last 50 contracts from email or the contract system
with legal operations: received, first opened, escalated, signed, sent. Ask whether the
4–6 days includes waiting for the vendor. **[Flagged: decides whether M1 and M2 are the
right targets]**

**U-3. Must a lawyer read every contract in full?** *Our recommendation: a lawyer
reads every contract, at a depth set by its category.*

The general counsel's rule names only counteroffers, so accepting a standard contract
without a full read is allowed by the brief. We recommend four categories
([02](02-delegation-analysis.md), the hardest call): 1 summary read (small, clean,
clearly no deviation), 2 full read (matches the playbook but worth checking), 3 team
review (two or more people), 4 senior review. This is **our** recommendation, not yet
the client's decision.

*Category 1* needs all of: annual value below a threshold the general counsel sets, no
personal data, not a critical service, every topic standard by rule at high confidence
with no flags, NC items or raises, and valid definitions line ranges. It is earned in **shadow mode**: lawyers still read in full and rate
whether the summary-first view was enough, and it goes live only after 59 passes
in a row (04 §5). **How many qualify is unknown:** we assume 40%, it may be 50% or
more, or far fewer; shadow mode measures it (01 has the range). If 40% of standard
contracts qualify (~84 a quarter, ~6–7 a week),
10 weeks of shadow mode give ~65 ratings, but any no-pass, fallback or relevant change
(04 §5) restarts the count, so category 1 most likely goes live some weeks after
go-live; fewer small deals means longer. Once live it saves about 31 hours a quarter net of its extra checks (01).

*Also to settle:* the value threshold, and what share of contracts fall under it (from
the U-2 sample).

*Validate:* the general counsel, at kickoff: the four categories, the
`summary_first_max_value` threshold, and 59 vs 30 passes. **[Flagged: changes 01's hours]**

**U-4. May vendor contracts be sent to an external AI model?** *(A-2)*

The design rests on one AI call that reads the whole contract (D-2). We assume yes:
the client engaged an AI delivery team, and the provider's commercial terms exclude
training on customer data. Still to confirm: whether the vendors' confidentiality
clauses allow a data processor, the provider's retention period, and data location.

*If wrong:* the same model must run inside the client's cloud tenancy, through their
cloud provider. That costs about 2–4 weeks of procurement and security review, but no
design change. If no hosted model is allowed at all, the project reduces to the
"playbook plus manual review" option ([02](02-delegation-analysis.md), alternatives).
Then most of the ~145-hour saving goes, and what remains is the playbook's effect on
over-escalation.

*Validate:* the general counsel and information security. Ask which AI providers or
cloud tenancies are approved for confidential third-party documents, and under what
data-retention terms. **[Assumed: confirm in week 1, before any real contract reaches
the model, including the U-1 backtest]**

**U-5. Is there a trusted record of who signed, and a queue system to route into?**
*(A-4, A-5, A-8, A-9)*

The release gate is only as strong as the identity behind each sign-off. The prototype
trusts names typed in a JSON file. Routing needs somewhere for the lanes to live, ideally
the client's existing contract system, so lawyers do not get a second place to look (03,
"How the team uses it").

*If wrong:* the web app needs its own single-sign-on integration and role groups. If
there is no contract system, we build queues too, which is a larger build than the
agent. Without trusted identity, the general counsel's rule is enforced only on paper.

The case library (I-8) also needs a home with the same access and retention rules as
the contracts, because it holds confidential terms and lawyers' comments.

Two policies sit with legal operations: replies leave legal only as the released
package (A-8), and the app uses the client's business calendar for SLAs (A-9). Without
A-8, the general counsel's rule is enforced up to release but not at sending; detector
7 still measures it.

*Validate:* legal operations and IT. Ask which contract system is used, whether it has
an API for tasks and documents, whether single sign-on exposes the lawyer and senior
lawyer roles, how long contract records may be kept, and whether legal will adopt the
"package only" sending policy. **[Flagged: blocks live routing]**

**U-6. How many senior lawyers are there, and can they meet a 1-day SLA?** *(A-7)*

The brief says "4 lawyers" and "escalated to a senior lawyer" without saying how many
of the 4 are senior. Our 10% gives ~30 escalations a quarter, which is ~2–3 a week, and
that is only a bottleneck with one senior lawyer or with late escalation (U-2).

*If wrong:* with one senior lawyer and a true escalation share above the stated 10%,
the senior lane misses its 1-day SLA. M3 does not improve, and the follow-up chain to
the general counsel (escalation table) fires every week. That would mean the general
counsel is acting as a second senior lawyer.

*Validate:* the team lead. Ask for the headcount by role, and count last quarter's
escalations from the senior lawyers' inbox. **[Assumed: validate before shadow mode]**

**U-7. Do contracts arrive as text-extractable files with their exhibits attached?**
*(A-3)*

D-1 fails closed on scans, tracked changes and near-empty text. The agent flags every
referenced exhibit that is missing (G-4).

*If wrong:* if 30% arrive as scans, ~90 contracts a quarter go to `EXTRACTION_FAILED`
and are reviewed by hand. At the design's ~29 minutes saved per contract, that is ~44
hours a quarter of saving lost, about 30% of the total. If exhibits routinely arrive separately, most contracts carry a
`missing_attachment` (escalate). The senior lane floods and M4 precision collapses.

*Validate:* sample 30 contracts from last quarter with legal operations. Count file
types, scans, tracked changes and missing exhibits. **[Assumed: validate before shadow
mode]**

**U-8. Can procurement fill the deal context at intake?** *(A-6)*

D-4 raises `context_missing` (deviation) when an optional field is missing. Annual value
(LC-D2, LC-E1, `high_value`), personal data (DP) and critical service (IP-E2, TM-E2) all
depend on it ([03a](03a-data-contracts.md) §2).

*If wrong:* every contract is at least `deviation`, so the standard lane (~210 a
quarter) moves to team review. Hours barely change, because lawyers read every
contract anyway, but M1 (standard back in 1 day) is lost for 70% of contracts.

*Validate:* the procurement lead. Ask whether annual value, currency, term, personal
data and "the business stops if this vendor stops" are known when a contract is sent to
legal, and whether they can be required fields on the request.
**[Assumed: validate before build of intake]**

**U-9. What is today's miss rate on risky clauses?**

M5 and the go-live gate say "no worse than today", but the client does not measure
today.

*If wrong (unknown):* the gate has no number to compare against. A spot-check miss rate
of, say, 5% cannot be judged good or bad.

*Validate:* before shadow mode, a lawyer who did not handle them blind re-reviews 30
contracts accepted last quarter (standard and negotiable) and records anything that
needed a higher lane. Thirty reviews with no misses bound the rate below about 10%; the
general counsel decides whether to pay for 59, which bounds it below 5%. If the
baseline finds no misses, the go-live bar becomes the general counsel's chosen
tolerance (10% or 5% upper bound) instead of "no worse than today". The same method is used for the spot-checks, so the baseline and the target
share one method ([01](01-problem-and-metrics.md), re-measurement).
**[Flagged: blocks the go-live gate]**

**U-10. Is a guided read really 60 minutes instead of 90?** *(A-10)*

All of 01's hours rest on it, and "90 minutes" is read as total team effort per
contract.

*If wrong:* at 75 minutes per guided full read, the saving drops from ~145 to about 90
hours a quarter (about 40 without category 1), and the case rests entirely on
turnaround. A summary read slower than 20 minutes shrinks category 1's ~31 hours the
same way; the shadow ratings log it.

*Validate:* the one-week time log during the build, then the guided-read pilot in the
last 2 weeks of shadow mode ([04](04-validation-design.md) §5). **[Assumed: measured
before go-live]**

**U-11. What do the build and the team's time cost?** *(A-11)*

01 assumes 10–14 engineer-weeks, 0.2 FTE to run, and a loaded legal rate of $150 an
hour.

*If wrong:* the hours already do not pay for the build and its running cost (01), so
the case rests on turnaround and risk. A larger build makes step 0 (playbook only) the
default scope.

*Validate:* the delivery lead's estimate after U-5, and finance's loaded rate.
**[Assumed: before the build is approved]**

---

## Questions for the first client call

| # | Question | Who | Settles |
| - | -------- | --- | ------- |
| 1 | Is the escalation line written down anywhere, with numbers? | Senior lawyers | U-1 |
| 2 | Where does a contract sit during the 4–6 days, and does that include vendor rounds? | Legal operations | U-2 |
| 3 | Can vendor contracts go to an external AI model? | General counsel, information security | U-4 |
| 3a | Do you agree a lawyer reads every contract in full, except small clean deals below a threshold you set? | General counsel | U-3 |
| 4 | Which contract system and sign-on do you use, and where are sign-offs recorded today? | Legal operations, IT | U-5 |
| 5 | How many senior lawyers are there, and how many escalations last quarter? | Team lead | U-6 |
| 6 | What do contracts look like when they arrive? | Legal operations | U-7 |
| 7 | Does procurement know the deal value and personal-data status at request time? | Procurement | U-8 |

## Must be true before live routing

U-4 confirmed in week 1. U-3 decided by the general counsel. U-1 v1 covers the
priority-1 topics. U-5 is settled, including the A-8 sending policy. U-9 and U-10 have
numbers. The gate in [04](04-validation-design.md) §5 is passed.

*Not listed:* generic items such as "lawyers may not trust the agent" or "data quality
may vary". They are true of every engagement and tell the reader nothing about this
one. The trust risk is covered by a specific control: detector 3 in
[04](04-validation-design.md) §4.
