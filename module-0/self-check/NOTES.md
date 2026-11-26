# NOTES: Module 0 technical self-check

**Date:** 2026-11-26

## What was built

`orders2json.py` was built by Claude Code from `SPEC.md`. I did not write the code by hand.
It uses only the Python standard library and was tested on Python 3.14.

```sh
python3 orders2json.py samples/input/check1_mixed.csv samples/output/check1_mixed.json
```

## Acceptance checks (from SPEC.md)

| # | Check | Input | Result |
| - | ----- | ----- | ------ |
| 1 | Valid and invalid rows are separated | `samples/input/check1_mixed.csv` | **Pass.** JSON holds A101, A103, A105 with integer `quantity`. Stdout shows `Read 5 rows: 3 valid, 2 rejected.` and lists line 3 (`"0"`) and line 5 (`"two"`) with reasons. Exit 0. |
| 2 | Empty input is handled cleanly | `samples/input/check2_header_only.csv` | **Pass.** JSON is `[]`. Stdout shows `Read 0 rows: 0 valid, 0 rejected.` Exit 0. |
| 3 | Malformed row does not stop the run | `samples/input/check3_malformed.csv` | **Pass.** Line 3 (B202) is reported as `malformed row: expected 3 fields, got 2`. B201 and B203 are in the JSON. Exit 0. |

All three checks passed on the first run, so there was no failure to diagnose.
As Part 7 asks, I added edge-case checks instead.

## Additional edge-case checks

| # | Check | Input | Result |
| - | ----- | ----- | ------ |
| 4 | Validation rule boundaries | `samples/input/check4_quantity_boundaries.csv` | **Pass.** `-3`, `2.5`, `1e3` and an empty value are rejected. `007` is accepted as `7`, and `"  4  "` is trimmed and accepted as `4`. |
| 5 | Zero-byte file | `samples/input/check5_zero_bytes.csv` | **Pass.** JSON is `[]`. Stdout shows `Read 0 rows: 0 valid, 0 rejected.` Exit 0. |
| 6 | Header missing a required column | `samples/input/check6_missing_column.csv` | **Pass.** Stderr shows `missing required column(s): product`. Exit 1, and no output file is written. |

Outputs for every check are in `samples/output/`. Check 6 has no output file, by design.

## Gap found in the spec

`SPEC.md` does not say what happens to a **completely blank line** between data rows.
The implementation skips blank lines and does not count them as rows. A blank line
has zero fields, so the alternative would be to reject it as a malformed row.
This is a gap in the specification, not a defect in the implementation. If I revised
the spec, I would add: "Blank lines are ignored and are not counted as rows."

## Account and usage

- **Account:** personal Claude Code session (not CodeMie).
- **Usage method:** fallback (Part 6). Per-session usage is not shown, so I record
  the start and end totals and the difference. I will raise this in **Support** so
  Admin & Operations can confirm the fallback for my setup.

| Date | Session | Start total | End total | Difference |
| ---- | ------- | ----------- | --------- | ---------- |
| 2026-11-26 | Module 0 self-check (spec, build, checks) | _TODO_ | _TODO_ | _TODO_ |
