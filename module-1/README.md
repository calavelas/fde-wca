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
into a **playbook** (our draft is `practice/docs/playbook-v0.md`; it starts incomplete and grows
weekly). One **AI call** reads each whole contract against it and suggests a lane:
one of four categories. Every finding quotes the contract, and code checks it. **A
lawyer reads every contract and signs; the AI never decides.** Time is cut by matching
the depth of the read to the risk:

| # | Category | Who reads |
| - | -------- | --------- |
| 1 | Matches the playbook, small deal, clearly no deviation | One lawyer reads the summary, every item, the definitions and the cited clauses |
| 2 | Matches the playbook, but fails a category 1 condition | One lawyer reads in full |
| 3 | Team review (negotiable deviations) | Two or more people: paralegal drafts the flagged clauses, lawyer reads in full and signs |
| 4 | Senior review (escalated or not-covered clauses) | Owner lawyer reads in full; a senior lawyer decides and signs the escalated items |

Category 1 is earned in shadow mode: on every candidate a lawyer reads the summary,
then the full contract, then marks the summary pass or no pass with a comment. It goes
live after 59 passes in a row.

A **release gate in code** releases one locked reply package, and only when the right
people have signed the exact wording. A **learning loop** (weekly clinic, blind spot-checks, case library)
improves the playbook.

## Layout

```
module-1/
  README.md                      this page
  practice/
    scenario-02-specs.md         the spec: Parts 1–5
    docs/
      03a-data-contracts.md      formats, hashes, CLI and messages
      playbook-v0.md             our assumed rules, for senior lawyers to correct
      overview.html              plain summary, discovery brief, design overview
      flow-diagram.html          the flow on one page
```

## Reading order

| # | Where | What it answers | Read if you have |
| - | ----- | --------------- | ---------------- |
| 1 | [Spec, Part 1](practice/scenario-02-specs.md#part-1-problem-statement-and-success-metrics) | What is wrong, what it costs, how success is measured (M1–M8) | 5 min |
| 2 | [Spec, Part 2](practice/scenario-02-specs.md#part-2-delegation-analysis) | What the AI does, what people do, and why (FA / AL / HL) | 5 min |
| 3 | [Spec, Part 3](practice/scenario-02-specs.md#part-3-agent-specification) | Exactly how it behaves: states, rules D-1…D-10, escalations, integrations | 20 min |
| 3a | [docs/03a-data-contracts.md](practice/docs/03a-data-contracts.md) | Formats, hashes, CLI and messages, for whoever builds it | reference |
| 4 | [Spec, Part 4](practice/scenario-02-specs.md#part-4-validation-design) | Edge cases, failure modes, quiet-failure detectors, the go-live gate, 44 build checks | 15 min |
| 5 | [Spec, Part 5](practice/scenario-02-specs.md#part-5-assumptions-and-unknowns) | Everything we assumed (U-1…U-11) and what to ask the client | 10 min |
| — | [docs/playbook-v0.md](practice/docs/playbook-v0.md) | Our assumed rules, framework fixed, content for senior lawyers to correct | reference |
| — | [docs/overview.html](practice/docs/overview.html) | A plain summary, the discovery brief and a design overview, for discussion | 5 min |
| — | [docs/flow-diagram.html](practice/docs/flow-diagram.html) | The whole flow on one page | 2 min |

In the key decisions below and inside the spec, "02" means Part 2, "03 D-5" means rule
D-5 in Part 3, and so on.

## Key decisions

| Decision | Where |
| -------- | ----- |
| The AI reads and routes; people accept and sign; code enforces the sign-off rule | 02 |
| Four categories: a lawyer reads every contract, at a depth set by risk (our recommendation, for the general counsel to confirm); the summary read is earned with 59 passes | 02, 03 D-5 |
| The playbook starts incomplete; uncovered wording escalates as "not covered" and is fixed weekly | 04 §5, U-1 |
| Rollout: playbook only (4 weeks), then shadow mode, then go-live on evidence; a pause switch at any time | 04 §5 |
| The escalation flag stays in every category: a lawyer or spot-checker who finds more raises it with a comment; nobody can lower one | 02, 03 D-5 |
| ~145 hours a quarter saved (32%): enough to cover running it, not the build; the case rests on turnaround and fewer missed risks | 01 |

## Status

Draft design, not built. Every rule in the playbook and every figure marked as an
assumption needs client confirmation (Part 5). The command-line prototype described in Part 3
and 03a has not been built yet.
