# Module 0 completion record

Onboarding and environment setup, completed before week 1. This file tracks each
part of the Module 0 guide and holds the notes the guide asks for "for your
completion record" (Parts 3 and 6).

**Participant:** Rustem Agziamov
**Last updated:** 2026-11-26

## Status

| Part | What | Done when | Status |
| ---- | ---- | --------- | ------ |
| 1 | Pre-reading | Read the three items | ☐ |
| 2 | Install and verify tools | `codemie-claude` runs; Dial opens | ☑ |
| 3 | Account and budget | Account chosen; credit visible or usage record confirmed | ◐ account chosen, confirmation pending |
| 4 | Working environment | Clone, edit, commit and push a Markdown repo | ☑ |
| 5 | Submission flow | Know where submissions go and what one looks like | ☐ |
| 6 | Read your usage | Usage reading recorded, or fallback confirmed | ☑ |
| 7 | Technical self-check | Package submitted; receipt confirmed in Support | ◐ built and pushed, not yet submitted |
| 8 | Live session (optional) | Attended, or recording watched | ☐ |
| 9 | Plan study time | Weekly blocks in calendar for all 15 weeks | ☐ |

☑ done · ◐ in progress · ☐ not started

## Part 1 — Pre-reading

- [ ] What this program is — and what it isn't
- [ ] The FDE role definition
- [ ] Addy Osmani (mindset preparation)

## Part 2 — Tools

- [x] CodeMie CLI installed: `@codemieai/code` 0.17.3, SSO profile signed in to
  `codemie.lab.epam.com` (`codemie profile login`)
- [x] Claude Code verified through CodeMie with a test request (2026-11-26):
  `codemie-claude --task "Reply with exactly: hello from codemie"` returned
  `hello from codemie`
- [x] Dial opens: <https://chat.lab.epam.com/> (checked 2026-11-26, signed in on DIAL 1.50)
- [ ] Optional: Cursor
- [ ] Optional: GitHub Copilot

**Version note.** Claude Code is v2.1.332. CodeMie's "supported" version is 2.1.281,
and `codemie install claude --supported` offers to downgrade to it. I did not downgrade:
`codemie-claude` works on 2.1.332, and the same binary is my primary tool through my
personal licence. If a CodeMie feature fails because of the version, I will downgrade then.

Day-to-day work runs on plain Claude Code under the personal licence (Part 3). CodeMie
is the verified backup, so the program allocation is available if personal limits run out.

## Part 3 — Account and budget

- **Account I work under:** personal Claude Code licence (subscription), not CodeMie.
- [ ] Confirm with Admin & Operations in **Support** that the Claude Code `/usage`
  per-session reading is an acceptable usage record for this setup.
- No API keys, client data or confidential material are stored in this repository.

## Part 4 — Working environment

- [x] Private GitLab repository: `git.epam.com/rustem_agziamov/fde-wca`, over SSH
- [x] Clone, branch, add, commit and push from the terminal
- [x] Markdown with headings, tables and code blocks (see `self-check/SPEC.md`)
- [x] Claude Code driven from a terminal inside the repository
- [ ] Editor with Markdown preview checked

## Part 5 — Submission flow

- [ ] Read the submission flow: one folder of Markdown per submission, uploaded to that
  gate's submissions module in Learn, before the close time of the booked slot
- [ ] Read the assessment and integrity policy section on late work (Part 10)

## Part 6 — Usage

- **Method:** per-session reading from Claude Code's `/usage` panel. This setup shows
  per-session usage, so the start/end totals fallback does not apply.
- **First reading:** 2026-11-26, Module 0 self-check session, estimated $0.93
  (claude-opus-5-5: 11.3k output, 1.4M cache read, 52.2k cache write). Full details in
  `self-check/NOTES.md`.

## Part 7 — Technical self-check

- [x] `SPEC.md`: one-page spec for `orders2json` (CSV of orders → JSON, positive-integer quantity rule)
- [x] Built by Claude Code from the spec; runs on the sample files
- [x] Three acceptance checks run and passed; three extra edge-case checks added
- [x] `NOTES.md` records the results, the account and the usage reading
- [x] Committed and pushed
- [ ] Package (`SPEC.md`, `NOTES.md`, `orders2json.py`, `samples/`) placed where
  Admin & Operations direct. Asked in Teams **Support**, since the guide does not name
  the Module 0 submissions folder.
- [ ] Admin & Operations confirmed receipt in **Support**

## Part 8 — Live session (optional)

- [ ] Attended the environment and submission-flow session, or watched the recording

## Part 9 — Study time

- [ ] Weekly study blocks in calendar for all 15 weeks
- [ ] Agreed with resource manager and project, if blocks fall in working hours
