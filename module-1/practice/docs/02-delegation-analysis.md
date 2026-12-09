# Delegation Analysis (Scenario 2)

Detailed part 2 of 5. The summary of the whole design is the spec,
[scenario-02-specs.md](../scenario-02-specs.md).

The problem is in [01](01-problem-and-metrics.md), the rules referenced as
D-1…D-10 in [03](03-agent-specification.md), the tests in
[04](04-validation-design.md) and the open questions in
[05](05-assumptions-and-unknowns.md).

## Levels

This analysis uses the three Week 1 levels:

- **FA:** fully agentic
- **AL:** agent-led, with human oversight
- **HL:** human-led, with agent support

Some parts are marked **plain automation: not an agent**. They are fixed rules, with
nothing for a model to do.

Three questions placed each part:

1. Does it commit the company to anything?
2. Can a wrong answer be caught later?
3. Is it a lookup or a judgment?

## The parts

| # | Part of the flow | Level | Justification |
| - | ---------------- | ----- | ------------- |
| 1 | **Intake and text extraction.** Receive the file and procurement's deal facts, and convert to text | **Plain automation: not an agent** | File conversion with no judgment. A failure goes to a lawyer as a manual review, which still releases through the same gate (D-1, D-7) |
| 2 | **Clause review against the playbook.** Read the whole contract, find each topic's clauses wherever they sit, and judge each against the playbook rules | **FA** | This is reading and matching against rules senior lawyers wrote, which is what the model is for. **Its one autonomous effect is routing**: the lane decides who looks first and how soon, never what is accepted or sent. Routing errors are measured in both directions: blind spot-checks in the standard and deviation lanes catch under-routing (M5), senior verdicts catch over-routing (M4). Its output is otherwise a proposal: every item must cite a rule id and quote its evidence, code checks both (D-3). No rule fitting means `escalate`; a rule fitting with ambiguous wording means `low` confidence, which keeps the contract out of category 1, so a lawyer reads it in full (D-3). A wrong `standard` still meets a lawyer at part 5, and the blind spot-checks at part 6 |
| 3 | **Cross-cutting flags.** Redefined terms, carve-outs, outside terms, missing exhibits, precedence, planted text, other risks (G-rules) | **FA** | Additive only: a flag can raise the tier, never lower it. Code sets each flag's severity, not the model (D-3) |
| 3a | **Answer the lawyer's follow-up questions** (chat on the reviewed contract) | **FA, information only** | It answers with quotes that code checks, and it cannot change any verdict, lane or sign-off (D-10). The real risk is a wrong "no": so an absence answer must list the sections searched, and the UI labels it "not a check". The lawyer still reads the contract and signs |
| 4 | **Verification, deal-context checks, tier, route and spot-check draw** | **Plain automation: not an agent** | Quote and rule checks, hidden-character and tripwire checks, deal-value threshold, highest severity wins, hash formula, task assignment, past-case summaries from a fixed template, automatic re-runs after a playbook recall (D-2a to D-5, D-7). There is nothing to interpret, and code can only raise a status |
| 5 | **Accept a contract** | **HL** | A lawyer accepts every contract before anything is released (D-7): after a summary read in category 1, a full read in categories 2–4. The agent supports; the lawyer leads and decides. See the hardest call below |
| 6 | **Full review of a spot-checked contract** | **HL** | A lawyer reads the whole contract before seeing the agent's report. It is the only way to measure what the agent misses (M5) |
| 7 | **Redline negotiable clauses** | **HL** | The paralegal drafts counter-language and a lawyer signs each clause. That is the general counsel's rule. The agent supplies the deviation list. Letting the agent draft redlines is rejected below |
| 8 | **Decide escalated items** | **HL, kept human-led on purpose** | A senior lawyer decides each item. New kinds of risk need legal judgment, and the general counsel holds them accountable for it. The agent's reasons and quotes are the brief. This stays human even if the model were perfect, because accountability cannot be delegated to a system that cannot hold it |
| 9 | **Release gate** | **Plain automation: not an agent** | Deterministic code checks names, roles, hashes, revision and the exact signed wording, then builds the one outbound package (D-7). The general counsel's rule is too important to depend on a model's judgment |
| 10 | **Send the reply to the vendor** | **Human, outside the system** | A person sends the released package and nothing else (A-8); a monthly audit checks it (M6). The agent never contacts a vendor |
| 11 | **Write and change the playbook** | **HL** | Deciding what counts as risky is the core legal judgment. A change needs a second senior lawyer's approval and a passing evaluation run (D-9). The agent supplies overturn statistics and candidate cases (D-8) |
| 12 | **Decision log and metrics** | **Plain automation: not an agent** | Append and count (D-8). Only a senior lawyer may record whether an escalation was needed |

## The boundary, in one sentence

The agent owns everything that **sorts, reads and points**. A named human owns every
decision that **commits the company to vendor terms**. Where they meet (accepting a
standard contract), the agent suggests with a summary and flags, and a lawyer reads and
decides; code, not the agent, sets how deep that read is.
Code, not the agent, checks that the right person signed.

## Codifiability check, per agentic step

| Part | What is codified | What remains model judgment |
| ---- | ---------------- | --------------------------- |
| 2 Clause review | The playbook: topics, rule ids, three positions per topic, "not covered → escalate" ([playbook-v0.md](playbook-v0.md)). Which past cases the agent sees (D-2a: tag filter, current playbook, senior-confirmed). The output schema. The checks that every topic is answered, every rule id exists and matches its verdict, and every quote is really in the contract (D-3) | Which clauses deal with which topic, and which rule the wording meets ("the twelve months before the claim" meets LC-S1). This is the core judgment, and it is why part 5 keeps a lawyer on every acceptance and part 6 measures misses blind |
| 3 Cross-cutting flags | G-rule types and severities, the hidden-character ranges and tripwire phrases checked by code (D-4) | Spotting a narrowing definition, a carve-out or an "other risk" in free wording. Output only adds work for a human |
| 2 Routing | The lane is the most severe item status (D-5); spot-check draw by hash | None beyond part 2's reading. Under-routing is measured blind (M5), over-routing by senior verdicts (M4) |

**What this shows:** model judgment is concentrated in **one place**, reading the
contract against the playbook. Everything around it is code that can only send work
up, plus humans on every commitment. The real playbook (U-1) is what makes that
judgment checkable. v0 is our assumption of what it holds, and the framework stays the
same when the senior lawyers replace it.

## The hardest call: can a standard contract be accepted without a lawyer?

The general counsel's rule names **counteroffers**, not acceptance, so the agent could
legally clear standard contracts alone (part 5 as FA). That would save the most time.

**Our recommendation: a lawyer reads and accepts every contract (part 5 as HL), and
the depth of the read follows the risk.** It is the delivery team's recommendation, to
be confirmed by the general counsel at kickoff (U-3):
- the lawyer's name is on the contract, so the lawyer must have read it;
- accepting unchanged vendor terms is itself a legal commitment, and one missed clause
  can cost more than a year of saved review time;
- the AI's accuracy on this client's contracts is unproven.

**Four categories.** Time is cut by reading less where the risk is low, never by
removing the lawyer:

| # | Category | Read |
| - | -------- | ---- |
| 1 | **Summary read**: matches the playbook, small deal, clearly no deviation | One lawyer, the summary-first view: the summary, every item, the definitions and the cited clauses |
| 2 | **Full read**: matches the playbook, worth checking | One lawyer, the full contract, guided by the report |
| 3 | **Team review**: negotiable deviations | Two or more people: the paralegal drafts changes on the flagged clauses only, the owner lawyer reads in full and signs each one |
| 4 | **Senior review**: escalated clauses | The owner lawyer reads in full; a senior lawyer decides and signs only the escalated items, from their quotes and context |

Category 1 needs **all** of these (D-5); a contract that matches the playbook but fails
any one is category 2:
- annual value below the general counsel's threshold (`summary_first_max_value`), in a
  known currency;
- `personal_data` is false and `critical_service` is false;
- every topic is standard by a playbook rule with confidence `high`, with no flags, no
  NC items and no raises;
- the agent returned valid definitions line ranges, so the summary view can show them.

Each condition alone is not enough. A small deal can still carry uncapped liability,
and "high confidence" is the AI grading itself, so it is never a reason to read less on
its own.

**Category 1 is earned in shadow mode, before go-live.** While lawyers still work as
today, each candidate is read in three steps, and every step is recorded:
1. **Summary:** the lawyer sees only the summary-first view and records a provisional
   decision.
2. **Full read:** the lawyer reads the full contract as usual.
3. **Pass or no pass, with a comment:** pass means nothing outside the summary would
   have changed the decision; no pass also lists the lines the summary missed.

No-pass ratings go to the weekly clinic, which fixes the playbook or tightens the
conditions. Category 1 goes live only after 59 passes in a row (04 §5); if they are not
there yet, the trial continues after go-live and those contracts stay category 2. Once
live, category 1 gets 20% spot-checks and 10% continued ratings; any no-pass rating, or a
raise or overturn on a spot-checked candidate, sends it back to trial.

**The escalation flag stays in every category.** A lawyer reading a contract in any
category, including a category 1 summary read, who finds something the agent under-rated raises it to team or senior review
with a comment, and a spot-check reader does the same for a blind finding (D-5, Raise).
Nobody can lower a category. Every raise and its comment is kept in the decision log
and the case library, counts toward the miss rate (M5) when it comes from a
spot-check, and is reviewed at the weekly clinic.

Code records which conditions each standard contract met, so the evidence can later
justify widening them (for example, a higher value threshold). If 40% of standard
contracts qualify, category 1 saves about **31 hours a quarter** net of its extra checks
(01).

The saving under our recommendation comes from **routing at upload** (no
read-then-requeue, fewer senior escalations) and from a guided read
([01](01-problem-and-metrics.md), rough impact).

## Other places the boundary could sit

| Option | Why we did not choose it |
| ------ | ------------------------ |
| **No agent: write the playbook down and let lawyers apply it** | This alone may fix much of the over-escalation, so it is **step 0 of the rollout** and is measured for 4 weeks ([04](04-validation-design.md) §5). If it meets M1–M3, we stop and build only the lightweight parts. It gives no fast intake, no consistent checking and no audit trail |
| **The agent drafts the redlines too (part 7 as AL)** | Saves paralegal time, but drafting counter-language needs approved fallback wording, which we do not know exists. Revisit once the playbook has it |
| **The agent clears standard contracts alone (part 5 as FA)** | Not recommended: a lawyer's name is on every contract (see the hardest call). Category 1 takes most of the time out of small clean deals without it |
| **The agent decides escalations using a confidence score (part 8 as AL)** | Moves judgment to the model on exactly the cases the general counsel worries about most. We do use confidence, but only to **add** attention: low confidence takes a contract out of category 1 (summary read) and says what is vague; it never clears or downgrades anything (D-3) |

## How the boundary can move

0. **Playbook only.** The written playbook, no agent, for 4 weeks.
1. **Shadow mode.** The agent reviews in parallel and lawyers work as today. Nothing is
   routed. See the gate in [04](04-validation-design.md) §5.
2. **Live routing.** The levels as in the table above. Live routing can be paused with
   one switch (D-5).

Parts 5 and 7–9 do not move to FA: a lawyer accepts every contract and the general
counsel's rule is fixed. What can change is how far the lane suggestions are trusted,
and how wide category 1 is, as precision, miss rates and ratings come in.

## Risks at the boundary

| Risk | What we do about it |
| ---- | ------------------- |
| Lawyers skim instead of reading because the AI report looks clean | Blind spot-checks and approval-time monitoring ([04](04-validation-design.md) §4) |
| A deviation-lane contract hides an escalate-worthy clause | Spot-checks cover the deviation lane too (D-5); the owner reads the whole contract |
| A category 1 summary read misses something outside the cited clauses | Strict conditions; earned with 59 passes first; 20% blind spot-checks and 10% continued ratings; one no-pass rating, or a raise or overturn on a spot-checked candidate, sends it back to trial automatically (04 §5) |
| An unusual term outside the seven topics and G-7's closed list sits in a category 1 contract | Accepted residual risk: the summary read cannot see it. Bounded by the value limit, no personal data, not critical, the 59-pass trial, and the 20% spot-checks and 10% ratings that read those contracts in full |
| A reply leaves legal outside the app | Release produces the only package; policy A-8; monthly audit (M6) |
| The model invents or misreads evidence | Every item must quote the contract; a quote not found escalates (D-3) |
| Flags fire so often that lawyers stop reading them | Overturn rate tracked per rule id; senior lawyers rewrite noisy rules (D-8) |
| Planted text steers the model | The model is told the contract is data; code checks hidden characters and tripwire phrases regardless (D-4); the release gate is code (D-7) |
| Senior lawyers do not have time to write thresholds | Without a playbook there is nothing to automate. This is the first blocker to confirm (U-1) |
