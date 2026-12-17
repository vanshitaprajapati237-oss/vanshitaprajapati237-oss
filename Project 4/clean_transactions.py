"""Task 01: clean retail transaction records. Standard library only.
Usage: python clean_transactions.py [input.csv] [output_folder]
"""
import csv, re, sys
from collections import Counter
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

FIELDS = ["order_id", "date", "region", "category", "quantity", "unit_price", "unit_cost", "returned"]
REGIONS = {"North", "South", "East", "West"}
CATEGORIES = {"Accessories", "Electronics", "Home", "Office"}

def number(text):
    try:
        value = Decimal(text.strip())
        return value if value.is_finite() else None
    except InvalidOperation:
        return None

def valid_date(text):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        return False
    try:
        date.fromisoformat(text)
        return True
    except ValueError:
        return False

def problems(r):
    found = []
    if not r["order_id"]: found.append("missing_order_id")
    if not valid_date(r["date"]): found.append("invalid_date")
    if not r["unit_price"]: found.append("missing_unit_price")
    elif (p := number(r["unit_price"])) is None or p <= 0: found.append("invalid_unit_price")
    q = number(r["quantity"])
    if q is None or q <= 0 or q != int(q): found.append("invalid_quantity")
    c = number(r["unit_cost"])
    if c is None or c < 0: found.append("invalid_unit_cost")
    if r["returned"] not in ("0", "1"): found.append("invalid_returned_flag")
    if r["region"] not in REGIONS: found.append("invalid_region")
    if r["category"] not in CATEGORIES: found.append("invalid_category")
    return found

def write(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

def main(source, out):
    source, out = Path(source), Path(out)
    if not source.is_file():
        sys.exit(f"ERROR: input file not found: {source.name}")
    with open(source, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, restval="")
        if reader.fieldnames is None:
            sys.exit("ERROR: input file is empty")
        if reader.fieldnames != FIELDS:
            sys.exit(f"ERROR: unexpected columns: {reader.fieldnames}")
        raw = list(reader)
    if not raw:
        sys.exit("ERROR: input has a header but no records")

    seen, unique, duplicates, log = set(), [], [], []
    def note(line, oid, issue, action, before="", after=""):
        log.append(dict(source_line=line, order_id=oid, issue=issue, action=action,
                        original_value=before, new_value=after))

    for line, row in enumerate(raw, start=2):
        key = tuple(row[k] for k in FIELDS)
        if key in seen:
            duplicates.append(dict(source_line=line, **row))
            note(line, row["order_id"], "exact_duplicate", "removed (first copy kept)")
        else:
            seen.add(key)
            unique.append((line, row))

    id_counts = Counter(row["order_id"].strip() for _, row in unique)
    clean, quarantine = [], []
    for line, original in unique:
        r = {k: (original[k] or "").strip() for k in FIELDS}
        r["category"] = r["category"].title()
        for k in FIELDS:
            if r[k] != original[k]:
                note(line, r["order_id"], f"inconsistent_{k}_label", "standardised",
                     repr(original[k]), repr(r[k]))
        issues = problems(r)
        if r["order_id"] and id_counts[r["order_id"]] > 1:
            issues.append("conflicting_order_id")
        if issues:
            quarantine.append(dict(source_line=line, **original, reason=";".join(issues)))
            for issue in issues:
                note(line, r["order_id"], issue, "quarantined", original.get(issue.split("_", 1)[1], ""))
        else:
            revenue = Decimal(0) if r["returned"] == "1" else number(r["quantity"]) * number(r["unit_price"])
            clean.append(dict(**r, revenue=f"{revenue:.2f}"))

    assert len(raw) == len(clean) + len(duplicates) + len(quarantine), "row counts do not reconcile"
    out.mkdir(parents=True, exist_ok=True)
    write(out / "retail-sales-clean.csv", FIELDS + ["revenue"], clean)
    write(out / "duplicate-rows.csv", ["source_line"] + FIELDS, duplicates)
    write(out / "quarantined-rows.csv", ["source_line"] + FIELDS + ["reason"], quarantine)
    write(out / "quality-log.csv",
          ["source_line", "order_id", "issue", "action", "original_value", "new_value"],
          sorted(log, key=lambda x: x["source_line"]))
    print(f"input={len(raw)} accepted={len(clean)} duplicates={len(duplicates)} quarantined={len(quarantine)}")
    print(f"returned_in_clean={sum(r['returned']=='1' for r in clean)} "
          f"revenue={sum(Decimal(r['revenue']) for r in clean):.2f}")
    print("issues:", dict(sorted(Counter(x["issue"] for x in log).items())))

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    main(sys.argv[1] if len(sys.argv) > 1 else here / "retail-sales-raw.csv",
         sys.argv[2] if len(sys.argv) > 2 else here)
