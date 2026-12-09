# Module 1: Scenario 2, Vendor Contract Clause Review

Practice deliverables for the EPAM AI Forward Deployed Engineer program, Module 1, in
the Gate 1 format. The client brief is Scenario 2 of the Module 1 scenario pool.

## The case in three lines

A legal team of 4 lawyers and 1 paralegal reviews ~300 vendor contracts a quarter at
~90 minutes each, yet procurement waits 4–6 business days. The general counsel's rule:
no counteroffer leaves legal without a named lawyer's sign-off on each negotiated
clause.

## Our answer in one paragraph

The slow part is not reading; it is that nobody has written down what is safe to pass
and what needs a senior lawyer, so work piles up there. Senior lawyers write that line
into a **playbook** (our draft is `playbook-v0.md`; it starts incomplete and grows
weekly). One **AI call** reads each whole contract against it and suggests a lane:
approve, team review or senior lawyer. Every finding quotes the contract, and code
checks it. **A lawyer reads every contract and signs; the AI never decides.** A small,
clean deal may later be accepted on a shorter summary-first read, but only after a
trial in which lawyers rate it on every such contract. A **release gate in code**
releases one locked reply package, and only when the right people have signed the
exact wording. A **learning loop** (weekly clinic, blind spot-checks, case library)
improves the playbook.

## Reading order

| # | File | What it answers | Read if you have |
| - | ---- | --------------- | ---------------- |
| 1 | [01-problem-and-metrics.md](01-problem-and-metrics.md) | What is wrong, what it costs, how success is measured (M1–M8) | 5 min |
| 2 | [02-delegation-analysis.md](02-delegation-analysis.md) | What the AI does, what people do, and why (FA / AL / HL) | 5 min |
| 3 | [03-agent-specification.md](03-agent-specification.md) | Exactly how it behaves: states, rules D-1…D-10, escalations, integrations | 20 min |
| 3a | [03a-data-contracts.md](03a-data-contracts.md) | Formats, hashes, CLI and messages, for whoever builds it | reference |
| 4 | [04-validation-design.md](04-validation-design.md) | Edge cases, failure modes, quiet-failure detectors, the go-live gate, 42 build checks | 15 min |
| 5 | [05-assumptions-and-unknowns.md](05-assumptions-and-unknowns.md) | Everything we assumed (U-1…U-11) and what to ask the client | 10 min |
| — | [playbook-v0.md](playbook-v0.md) | Our assumed rules, framework fixed, content for senior lawyers to correct | reference |
| — | [overview.html](overview.html) | A plain summary, the discovery brief and a design overview, for discussion | 5 min |

## Key decisions

| Decision | Where |
| -------- | ----- |
| The AI reads and routes; people accept and sign; code enforces the sign-off rule | 02 |
| A lawyer reads every contract in full (our recommendation, for the general counsel to confirm); summary-first only for small clean deals, after a rated trial | 02, 03 D-5 |
| The playbook starts incomplete; uncovered wording escalates as "not covered" and is fixed weekly | 04 §5, U-1 |
| Rollout: playbook only (4 weeks), then shadow mode, then go-live on evidence; a pause switch at any time | 04 §5 |
| Saved hours alone do not pay for the build; the case rests on turnaround and fewer missed risks | 01 |

## Status

Draft design, not built. Every rule in the playbook and every figure marked as an
assumption needs client confirmation (05). The command-line prototype described in 03
and 03a has not been built yet.
