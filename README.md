# Retail Transaction Cleaning — Project Submission

**Program:** Data Analyst Internship  
**Task:** Task 01 — Clean transaction records  
**Dataset:** Fictional/synthetic retail practice data supplied with the assignment.

## 1. Objective
Inspect duplicate order IDs, invalid dates and missing prices. Produce a clean CSV, quality log, validation evidence and a reproducible original-to-output workflow.

## 2. Input files
- `retail-sales-raw-original.csv` — unchanged copy of the supplied source input (525 rows, 8 fields).
- `data-dictionary.xlsx` — supplied field definitions.
- `validation-template-original.csv` — unchanged supplied validation template.
- `task-brief.pdf` and `learning-guide.pdf` — supplied assignment instructions.

## 3. Cleaning workflow
1. Read the original CSV without overwriting it.
2. Remove exact duplicate rows, keeping the first occurrence.
3. Parse `date` strictly using `YYYY-MM-DD`; rows that fail are quarantined.
4. Quarantine rows where `unit_price` is missing. No prices are imputed.
5. Trim leading/trailing whitespace from `category` and standardize labels to title case in accepted records.
6. Calculate `sales_amount = quantity × unit_price` for valid non-returned records. Accepted returned records receive `sales_amount = 0.00`.
7. Reconcile accepted, duplicate and quarantined rows and run the three validation cases.

## 4. Results
- Input records: **525**
- Exact duplicate rows removed: **25**
- Rows after exact deduplication: **500**
- Invalid dates after deduplication: **10**
- Missing `unit_price` after deduplication: **8**
- Rows with both issues (overlap): **1**
- Unique quarantined rows (union of issues): **17**
- Accepted clean records: **483**
- Reconciliation: **483 accepted + 25 exact duplicate copies + 17 quarantined = 525 source rows.**

## 5. Deliverables
- `retail-sales-clean.csv` — accepted, standardized records plus `sales_amount`.
- `quality-log.csv` — issue counts, rules, actions and evidence.
- `quarantined-records.csv` — rows excluded from clean output with reason(s).
- `exact-duplicate-rows.csv` — duplicate copies removed; first copy retained in processing.
- `validation-results.csv` and `validation-template-completed.csv` — three test cases with expected/observed results and evidence.
- `clean_retail_sales.py` — reproducible cleaning script.
- `run-summary.csv` — machine-readable run statistics.
- `PROJECT-REPORT.pdf` — concise report.
- Supplied source files are retained unchanged alongside the outputs.

## 6. Validation
T01 normal input: expected 483 accepted records, 25 duplicate copies removed and 17 quarantined; observed PASS.  
T02 empty input: expected no crash and zero output rows; observed PASS.  
T03 constraint violation: synthetic negative quantity must raise `ValueError`; observed PASS.

## 7. Assumptions and limitations
- An exact duplicate means every source field matches; only later copies are removed.
- Repeated `order_id` values are checked after exact duplicate removal. In this dataset, no repeated IDs remain in accepted records. Distinct records must not be removed merely because amounts match.
- Dates are accepted only in strict ISO `YYYY-MM-DD` format. Invalid values are quarantined, not guessed or repaired.
- Missing `unit_price` values are quarantined; no imputation is performed.
- The data dictionary does not specify a currency, so `sales_amount` is reported without a currency symbol.
- Returned records are retained in the clean dataset but their `sales_amount` is set to zero for sales aggregation. No refund accounting is inferred.
- Negative quantity is treated as a documented constraint violation in validation; no such negative quantity was present in the supplied raw dataset.
- This is a fictional practice case, not a real client engagement.

## 8. Reproduction
Use Python 3 with `pandas` and `numpy` installed. Keep this folder together, then run:

```bash
python clean_retail_sales.py
```

The script reads `retail-sales-raw-original.csv` from this folder and regenerates the clean CSV, quarantine CSV and run summary. The original input is not modified.
