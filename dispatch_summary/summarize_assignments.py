"""Weekly territory-assignment summary from a Dispatch Assignment Sheet.

Reads the territory-level table on the 'Assignments (2)' sheet (the block whose
first cell is 'Territory'), then prints:
  - who covered each territory each day
  - how many territory-days each person covered (busiest first)

Usage:
  python3 summarize_assignments.py <path-to-xlsx> [output.md]

Runs locally only. Nothing is uploaded anywhere.
"""
import sys
import warnings
from collections import Counter

import openpyxl

SHEET = "Assignments (2)"
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def clean(value):
    return str(value).strip() if value not in (None, "") else ""


def read_territory_table(path):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[SHEET]
    rows = list(ws.iter_rows(values_only=True))

    header_idx = next(
        i for i, r in enumerate(rows) if r and "Territory" in [clean(c) for c in r]
    )
    header = [clean(c) for c in rows[header_idx]]
    name_col = header.index("Territory")
    day_cols = {d: header.index(d) for d in DAYS if d in header}

    table = []
    for r in rows[header_idx + 1:]:
        name = clean(r[name_col]) if r and len(r) > name_col else ""
        if not name or name == "-":
            continue  # region label rows and blank spacer rows
        table.append((name, {d: clean(r[c]) for d, c in day_cols.items()}))
    return day_cols.keys(), table


def split_people(cell):
    # A cell can list two people with "/" when they share a territory that day.
    return [p.strip() for p in cell.split("/") if p.strip() and p.strip() != "-"]


def build_markdown(days, table):
    days = [d for d in DAYS if d in days]
    lines = ["# Weekly territory assignments", ""]
    lines.append("| Territory | " + " | ".join(days) + " |")
    lines.append("|---|" + "---|" * len(days))
    for name, cells in table:
        lines.append(
            f"| {name} | " + " | ".join(cells.get(d) or "-" for d in days) + " |"
        )

    counts = Counter()
    for _, cells in table:
        for d in days:
            for person in split_people(cells.get(d, "")):
                counts[person] += 1

    lines += ["", "## Coverage load (territory-days per person)", ""]
    lines.append("| Person | Territory-days |")
    lines.append("|---|---|")
    for person, n in counts.most_common():
        lines.append(f"| {person} | {n} |")
    lines.append("")
    return "\n".join(lines)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    days, table = read_territory_table(sys.argv[1])
    md = build_markdown(days, table)
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", encoding="utf-8") as f:
            f.write(md)
        print(f"Wrote {sys.argv[2]}")
    else:
        print(md)


if __name__ == "__main__":
    main()
