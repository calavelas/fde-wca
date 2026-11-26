#!/usr/bin/env python3
"""orders2json: validate a CSV of orders and convert the valid rows to JSON.

Usage: python orders2json.py <input.csv> <output.json>
See SPEC.md for the full behaviour.
"""

import csv
import json
import sys

REQUIRED_COLUMNS = ("order_id", "product", "quantity")


def parse_quantity(raw):
    """Return the quantity as an int if it is a positive integer, else None."""
    value = raw.strip()
    if not value or not all(c in "0123456789" for c in value):
        return None
    number = int(value)
    return number if number >= 1 else None


def process(input_path):
    """Read the CSV. Return (valid_rows, rejected, total_rows).

    rejected is a list of (line_number, order_id, reason).
    Raises ValueError if the header is missing a required column.
    """
    with open(input_path, newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if header is None:  # zero-byte file
            return [], [], 0
        header = [name.strip() for name in header]
        missing = [col for col in REQUIRED_COLUMNS if col not in header]
        if missing:
            raise ValueError(f"missing required column(s): {', '.join(missing)}")

        valid, rejected, total = [], [], 0
        order_id_index = header.index("order_id")
        for fields in reader:
            line = reader.line_num
            if not fields:  # skip fully blank lines; they are not rows
                continue
            total += 1
            fields = [value.strip() for value in fields]
            order_id = fields[order_id_index] if order_id_index < len(fields) else ""
            if len(fields) != len(header):
                reason = f"malformed row: expected {len(header)} fields, got {len(fields)}"
                rejected.append((line, order_id, reason))
                continue
            row = dict(zip(header, fields))
            quantity = parse_quantity(row["quantity"])
            if quantity is None:
                reason = f'quantity "{row["quantity"]}" is not a positive integer'
                rejected.append((line, order_id, reason))
                continue
            row["quantity"] = quantity
            valid.append(row)
        return valid, rejected, total


def main(argv):
    if len(argv) != 3:
        print("Usage: python orders2json.py <input.csv> <output.json>", file=sys.stderr)
        return 1
    input_path, output_path = argv[1], argv[2]
    try:
        valid, rejected, total = process(input_path)
    except OSError as error:
        print(f"Error: cannot read {input_path}: {error.strerror}", file=sys.stderr)
        return 1
    except ValueError as error:
        print(f"Error: {input_path}: {error}", file=sys.stderr)
        return 1

    with open(output_path, "w", encoding="utf-8") as handle:
        json.dump(valid, handle, indent=2)
        handle.write("\n")

    print(f"Read {total} rows: {len(valid)} valid, {len(rejected)} rejected.")
    if rejected:
        print("Rejected:")
        for line, order_id, reason in rejected:
            print(f"  line {line} (order_id={order_id}): {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
