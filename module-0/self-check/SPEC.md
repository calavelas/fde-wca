# SPEC: `orders2json` — validate a CSV of orders and convert it to JSON

## Purpose

Turn an exported CSV of orders into clean JSON that downstream tools can load,
dropping any row whose quantity is unusable and telling the operator exactly
which rows were dropped and why.

## Interface

```sh
python orders2json.py <input.csv> <output.json>
```

- Python 3.10+, standard library only. No third-party packages.
- Exit code `0` when the run completes (even if some rows are rejected).
- Exit code `1` when the run cannot complete: input file missing or unreadable,
  or the header is missing a required column. In that case no output file is written.

## Input

A UTF-8 CSV file with a header row. Required columns (any order, extra columns allowed):

| Column     | Meaning                    |
| ---------- | -------------------------- |
| `order_id` | Order identifier (string)  |
| `product`  | Product name (string)      |
| `quantity` | Number of units ordered    |

Leading and trailing whitespace in each value is ignored.

## Output

1. **JSON file** at `<output.json>`: an array of objects, one per valid row, in input
   order. Keys are the CSV header names. `quantity` is written as a JSON integer;
   all other values are strings.
2. **Summary on stdout**:

   ```
   Read 5 rows: 3 valid, 2 rejected.
   Rejected:
     line 3 (order_id=A102): quantity "0" is not a positive integer
     line 5 (order_id=A104): quantity "two" is not a positive integer
   ```

   Line numbers are physical line numbers in the input file (the header is line 1).
   If nothing is rejected, the `Rejected:` block is omitted.

## Validation rule

A row is valid only if `quantity` is a **positive integer**: after trimming, it
consists only of the digits `0-9` and its value is ≥ 1. So `0`, `-3`, `2.5`,
`1e3`, `two` and an empty value are all rejected. Leading zeros (`007`) are accepted.

## Edge cases

- **Empty file** (zero bytes, or a header and no data rows): write `[]` to the
  output file, print `Read 0 rows: 0 valid, 0 rejected.`, exit `0`.
- **Malformed row** (a different number of fields from the header): reject it with
  reason `malformed row: expected 3 fields, got N` and keep processing.

## Acceptance checks

1. **Valid and invalid rows are separated**
   - *Given* a CSV with 5 data rows, where 2 have quantity `0` and `two`,
   - *when* I run `orders2json.py`,
   - *then* the JSON file contains exactly the 3 valid rows, with `quantity` as an
     integer, and stdout reports `3 valid, 2 rejected` with the line number and
     reason for each rejected row.

2. **Empty input is handled cleanly**
   - *Given* a CSV containing only the header row,
   - *when* I run `orders2json.py`,
   - *then* the JSON file contains `[]`, stdout reports `Read 0 rows: 0 valid, 0 rejected.`,
     and the exit code is `0`.

3. **Malformed row does not stop the run**
   - *Given* a CSV where one row has 2 fields instead of 3, and the other rows are valid,
   - *when* I run `orders2json.py`,
   - *then* that row is reported as `malformed row: expected 3 fields, got 2`, every
     other valid row appears in the JSON, and the exit code is `0`.

## Out of scope

Deduplicating orders, validating `order_id` or `product`, delimiters other than
comma, and encodings other than UTF-8.
