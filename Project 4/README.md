# Task 01: Clean transaction records

Simulated retail profitability project (fictional practice data, not a real client).

## Results
| Measure | Count |
|---|---|
| Raw records | 525 |
| Exact duplicates removed | 25 |
| Quarantined records | 17 |
| Accepted clean records | 483 |
| Returned records within clean file | 39 |
| Revenue, valid non-returned records | 699,180.00 |

Reconciliation: 483 + 25 + 17 = 525.

Quarantine reasons: 9 rows with an invalid date only, 7 with a missing unit_price only, 1 with both.
The raw file has 12 invalid dates and 10 missing prices; 2 of each were in duplicate copies that were removed.
8 category labels in retained rows were standardised.

## Duplicate order IDs
The raw file has 500 distinct order IDs across 525 rows. All 25 repeats are exact copies of an earlier row,
so the first copy was kept. No ID has two conflicting versions.

## Workflow (original to output)
1. Read `retail-sales-raw.csv` (never modified).
2. Remove exact duplicates (all 8 raw fields equal), keeping the first copy.
3. Trim spaces; apply title case to category.
4. Validate each row. Failing rows go to `quarantined-rows.csv` with their original values.
5. Calculate revenue and write the clean file and quality log.

## Rules and assumptions
- Date must be a real date in YYYY-MM-DD format. Invalid dates are not guessed.
- unit_price must be present and above 0. Missing prices are not imputed.
- quantity is a positive whole number; unit_cost is 0 or more; returned is 0 or 1 (1 = returned).
- Region is North, South, East or West; category is Accessories, Electronics, Home or Office.
- An order ID with differing records is quarantined.
- revenue = quantity x unit_price; returned rows are kept with revenue 0.
- Currency is not stated in the data dictionary, so none is shown.

## How to reproduce
Requires Python 3.8 or later, no extra packages. From this folder:

    python clean_transactions.py
    python run_validation.py

## Files
- `retail-sales-raw.csv`: original input
- `retail-sales-clean.csv`: **main output**
- `quality-log.csv`: every issue and action, by source line
- `quarantined-rows.csv`: rows set aside (removed duplicates are listed in the quality log; rerunning the script also writes `duplicate-rows.csv`)
- `clean_transactions.py`: cleaning script
- `run_validation.py`: test runner
- `synthetic-test-input.csv`: made-up data for test T03 only
- `validation-results.csv`, `validation-evidence.txt`: test results and evidence
- `Task01_Presentation.pptx`: presentation slides
- `README.md`: this report

## Limitations
- Quarantined rows need correction from a source system before they can be used, so revenue is understated by any valid sales among them.
- Exact-duplicate matching would not catch the same sale entered under a different order ID.
- Profit and margin analysis are outside this task.
