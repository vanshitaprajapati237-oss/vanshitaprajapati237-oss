RETAIL PROFITABILITY PROJECT SUBMISSION
======================================

This is a fictional practice dataset prepared for the SWYNEX Technologies Data Analyst Internship.
The folder is intentionally flat: all deliverables are in this one folder, with no subfolders.

FILES
-----
original_raw_input.csv
    Unchanged copy of the supplied 525-row source CSV.
clean_retail_sales.csv
    Accepted, deduplicated, validated records with calculated financial fields.
quarantined_records.csv
    Deduplicated rows excluded because the date is invalid and/or unit_price is missing.
quality_log.csv
    Row reconciliation and quality metrics.
validation_evidence.csv
    Expected/observed results and evidence for five test cases.
task1_quality_and_validation.xlsx
    Spreadsheet version of quality log and validation evidence.
interactive_dashboard.html
    Interactive management dashboard with month and region filters and reset.
dashboard_preview.png
    Static dashboard preview image.
dashboard_validation.xlsx
    Regional/all-region net-sales validation workbook.
retail-data-dictionary.csv
    Supplied data dictionary.
validation-template.csv
    Supplied Task 01 validation template, preserved as reference.
dashboard-brief.pdf, task-brief.pdf, learning-guide.pdf
    Supplied project briefs/reference documents.

TASK 01 DATA CLEANING METHOD
----------------------------
1. Source input: retail-sales-raw.csv (525 rows, 8 fields).
2. Removed exact duplicate rows, keeping the first occurrence. Removed: 25.
3. Trimmed category labels and standardized them to title case.
4. Parsed dates strictly using YYYY-MM-DD. Invalid dates were not guessed or repaired.
5. Quarantined rows with invalid dates or missing unit_price. No price imputation was performed.
6. Calculated net_sales = quantity * unit_price for non-returned records.
7. Calculated cost_of_goods = quantity * unit_cost for non-returned records.
8. Calculated gross_profit = net_sales - cost_of_goods and profit_margin_pct.
9. Retained returned records in the clean file for traceability, but set their sales/cost/profit/units contribution to zero.

RECONCILIATION
--------------
Input rows: 525
Exact duplicates removed: 25
Rows after deduplication: 500
Quarantined rows (invalid date and/or missing unit_price): 17
Accepted clean rows: 483
Check: 8 accepted + 17 quarantined = 500 deduplicated rows.

FINANCIAL DEFINITIONS
---------------------
Currency: INR (₹), as used for presentation; the source dictionary does not specify a currency.
Units: items.
Net sales: quantity × unit_price for returned=0 records.
Cost of goods: quantity × unit_cost for returned=0 records.
Gross profit: net sales − cost of goods.
Profit margin: gross profit ÷ net sales × 100.
Returned rows are retained but excluded from financial KPIs.

DASHBOARD
---------
The dashboard has four KPI cards (net sales, gross profit, units sold, profit margin), monthly net-sales trend, category profit margin, regional net-sales comparison, month and region filters, date coverage, and reset filters. The dashboard is a standalone HTML file; open it in a modern browser. It needs no external library.

LIMITATION / TASK 02 RECONCILIATION
----------------------------------
The dashboard brief asks that filtered KPI values reconcile to Task 02. No Task 02 output or reference KPI file was supplied with this upload. Therefore dashboard_validation.xlsx compares the dashboard calculation to an independent recalculation from the supplied clean dataset. Final reconciliation against Task 02 must be completed when that Task 02 result is available.

VALIDATION
----------
See validation_evidence.csv and task1_quality_and_validation.xlsx. Cases include normal input, empty input simulation, constraint violation, exact duplicate handling, and financial calculation. Empty input was simulated as a test; the supplied source was not altered.

ASSUMPTIONS AND LIMITATIONS
---------------------------
- The dataset is synthetic, per the brief.
- Exact duplicate means all source fields match; distinct transactions are not removed just because amounts match.
- No values were invented to fill missing prices or invalid dates.
- The source data dictionary describes field meanings but does not define currency; dashboard uses INR display convention as a presentation assumption.
- The source dataset contains 525 records and 8 fields, matching the learning guide.
- This is an analytical practice submission, not a production system.

REPRODUCIBILITY
---------------
Requires Python 3 with pandas and numpy to rerun the data-cleaning steps. Dashboard viewing requires only a modern web browser. Source input remains preserved as original_raw_input.csv.
