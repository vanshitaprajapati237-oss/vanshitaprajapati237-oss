"""
Retail transaction cleaning - SWYNEX Data Analyst Internship Task 01
Run: python clean_retail_sales.py
Requires: pandas, numpy
"""
from pathlib import Path
import pandas as pd
import numpy as np

REQUIRED = ["order_id","date","region","category","quantity","unit_price","unit_cost","returned"]

def clean_transactions(df):
    if df is None or len(df) == 0:
        return (pd.DataFrame(columns=REQUIRED+["sales_amount"]),
                pd.DataFrame(columns=REQUIRED+["quarantine_reason"]),
                {"input_rows": 0, "exact_duplicates_removed": 0, "quarantined_rows": 0, "accepted_rows": 0})
    missing_cols = [c for c in REQUIRED if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")
    work = df.copy()
    if (pd.to_numeric(work["quantity"], errors="coerce").dropna() < 0).any():
        raise ValueError("Constraint violation: quantity must be non-negative.")
    input_rows = len(work)
    duplicate_mask = work.duplicated(keep="first")
    work = work.loc[~duplicate_mask].copy()
    parsed = pd.to_datetime(work["date"], format="%Y-%m-%d", errors="coerce")
    missing_price = work["unit_price"].isna()
    invalid_date = parsed.isna()
    quarantine_mask = invalid_date | missing_price
    quarantine = work.loc[quarantine_mask].copy()
    quarantine["quarantine_reason"] = [
        ";".join((["invalid_date"] if pd.isna(parsed.loc[i]) else []) +
                 (["missing_unit_price"] if pd.isna(work.loc[i,"unit_price"]) else []))
        for i in quarantine.index
    ]
    accepted = work.loc[~quarantine_mask].copy()
    accepted["date"] = parsed.loc[~quarantine_mask].dt.strftime("%Y-%m-%d")
    accepted["category"] = accepted["category"].astype("string").str.strip().str.title()
    returned = pd.to_numeric(accepted["returned"], errors="coerce").eq(1)
    accepted["sales_amount"] = np.where(
        returned, 0.0,
        pd.to_numeric(accepted["quantity"]) * pd.to_numeric(accepted["unit_price"])
    ).round(2)
    accepted = accepted[REQUIRED+["sales_amount"]]
    stats = {
        "input_rows": input_rows,
        "exact_duplicates_removed": int(duplicate_mask.sum()),
        "rows_after_deduplication": int(len(work)),
        "invalid_date_rows_after_deduplication": int(invalid_date.sum()),
        "missing_unit_price_rows_after_deduplication": int(missing_price.sum()),
        "overlap_invalid_date_and_missing_price": int((invalid_date & missing_price).sum()),
        "quarantined_rows": int(quarantine_mask.sum()),
        "accepted_rows": int(len(accepted)),
        "duplicate_order_id_rows_after_exact_deduplication": int(accepted["order_id"].duplicated(keep=False).sum()),
        "returned_accepted_rows": int(returned.sum()),
        "non_returned_accepted_rows": int((~returned).sum()),
        "sales_amount_total_non_returned": round(float(accepted.loc[~returned,"sales_amount"].sum()),2),
    }
    return accepted, quarantine, stats

def main():
    here = Path(__file__).resolve().parent
    source = here / "retail-sales-raw-original.csv"
    if not source.exists():
        source = here / "retail-sales-raw.csv"
    raw = pd.read_csv(source)
    clean, quarantine, stats = clean_transactions(raw)
    clean.to_csv(here / "retail-sales-clean.csv", index=False)
    quarantine.to_csv(here / "quarantined-records.csv", index=False)
    pd.DataFrame([{"metric": k, "value": v} for k,v in stats.items()]).to_csv(here / "run-summary.csv", index=False)
    print("Cleaning complete:", stats)

if __name__ == "__main__":
    main()
