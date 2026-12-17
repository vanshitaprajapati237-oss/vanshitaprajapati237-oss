#!/usr/bin/env python3
"""Reproduce the SWYNEX retail transaction cleaning outputs.
Usage: python run_project.py retail-sales-raw_original.csv
Requires: pandas, numpy
"""
import sys
from pathlib import Path
import pandas as pd
import numpy as np

def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("retail-sales-raw_original.csv")
    if not source.exists():
        raise SystemExit(f"ERROR: input file not found: {source}")
    raw = pd.read_csv(source)
    if raw.empty:
        raise SystemExit("ERROR: input file is empty; no output generated.")
    required = {"order_id","date","region","category","quantity","unit_price","unit_cost","returned"}
    missing = required - set(raw.columns)
    if missing:
        raise SystemExit(f"ERROR: required columns missing: {sorted(missing)}")
    dup = raw.duplicated(keep="first")
    duplicates = raw.loc[dup].copy()
    dedup = raw.loc[~dup].copy()
    parsed = pd.to_datetime(dedup["date"], format="%Y-%m-%d", errors="coerce")
    invalid = parsed.isna()
    missing_price = dedup["unit_price"].isna()
    bad = invalid | missing_price
    quarantine = dedup.loc[bad].copy()
    quarantine["exclusion_reason"] = np.select(
        [invalid.loc[bad] & missing_price.loc[bad], invalid.loc[bad], missing_price.loc[bad]],
        ["Invalid date and missing unit_price","Invalid date","Missing unit_price"], default="Other")
    clean = dedup.loc[~bad].copy()
    clean["date"] = parsed.loc[~bad].dt.strftime("%Y-%m-%d")
    clean["category"] = clean["category"].astype(str).str.strip().str.title()
    clean["region"] = clean["region"].astype(str).str.strip()
    clean.to_csv("cleaned_transactions.csv", index=False)
    duplicates.to_csv("duplicate_records_removed.csv", index=False)
    quarantine.to_csv("quarantined_records.csv", index=False)
    print(f"Input={len(raw)}; duplicates={len(duplicates)}; quarantined={len(quarantine)}; accepted={len(clean)}")
    assert len(raw) == len(duplicates) + len(quarantine) + len(clean), "Reconciliation failed"

if __name__ == "__main__":
    main()
