# SWYNEX Data Analyst Internship — Retail Transaction Cleaning

## Project scope
Task 01: Clean transaction records from the supplied fictional retail practice dataset. The source brief requires inspection of duplicate order IDs, invalid dates and missing prices; a clean CSV, quality log, validation evidence, README/report, and reproducible workflow.

## Input files
- `retail-sales-raw_original.csv` — unchanged copy of the supplied 525-row source.
- `data-dictionary.csv` — supplied field definitions.
- Original task brief, learning guide, KPI definitions, validation template, and analysis template are included in this same folder.

## Cleaning workflow and rules
1. Read the original input without modifying it.
2. Remove exact full-row duplicates, keeping the first occurrence.
3. Parse `date` strictly as `YYYY-MM-DD`.
4. Quarantine rows with invalid dates or missing `unit_price`; a row meeting both conditions is counted once.
5. Trim whitespace and standardize category labels to title case in accepted rows.
6. Retain original transaction columns in `cleaned_transactions.csv`.

## Results
- Input rows: **525**
- Exact duplicate rows removed: **25**
- Rows after deduplication: **500**
- Invalid dates after deduplication: **10**
- Missing `unit_price` after deduplication: **8**
- Unique quarantined rows: **17**
- Accepted clean rows: **483**
- Reconciliation: **525 = 25 + 17 + 483**

## KPI analysis (Task 02 reference definitions)
- Net sales: **₹699,180.00**
- Gross profit: **₹244,662.88**
- Gross margin: **34.99%**
- Return rate: **8.07%** (39 returned / 483 valid transactions)

Returned transactions remain in the valid-transaction denominator for return rate, but are excluded from sales and gross-profit calculations as specified by the KPI definitions.

## Validation
`validation_results.csv` contains three cases: normal input, missing/empty input handling, and invalid-date/missing-price constraint handling.

## Reproduction
Use Python 3 with `pandas` and `numpy` installed. From this folder run:
`python run_project.py retail-sales-raw_original.csv`

## Assumptions and limitations
- The dataset is a fictional practice case.
- Duplicate removal uses exact full-row equality; distinct rows are not deleted merely because amounts match.
- The guide specifies invalid dates and missing `unit_price` for quarantine. No additional business rules were invented.
- The dataset does not declare a currency. ₹ is a display convention only and should be confirmed if the source currency is later established.
- No accounts, production systems or external services were accessed.
