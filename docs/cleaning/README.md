Data cleaning
=============

Script: scripts/clean_data.py. It reads the 7 raw Dunnhumby files from data/raw (never modified) and writes the cleaned tables to data/processed. Run it from the project root with python scripts/clean_data.py.


What comes out
--------------

- transactions_clean.csv: 2,548,569 rows, 2,500 households. It is about 163 MB, so it is not committed.
- transactions_excluded.csv: every row we removed, with an exclude_reason column.
- products_clean.csv: products with an is_non_merch flag.
- demographics_clean.csv: 801 households, marital status mapped to Married, Single or Unknown.
- campaign_desc_clean.csv, campaign_table_clean.csv: the 30 campaigns and which households received them.
- coupon_clean.csv, coupon_redempt_clean.csv: coupons and redemptions.
- reports/cleaning_log.csv, reports/data_quality_checks.csv and reports/data_quality_report.md: row counts for every step and the integrity checks.

The row counts add up: 2,595,732 raw rows = 2,548,569 clean + 14,466 zero quantity + 32,697 non-merchandise. Nothing disappears without a record.


What we removed and why
-----------------------

Rows with quantity 0 (14,466 rows, sales value 19.28 in total). There was no actual purchase.

Non-merchandise rows (32,697 rows, sales value 681,624.17, touching 2,089 households). These are fuel, coupon lines, store supplies, postal and charity items and miscellaneous transactions. They are not shopping behavior. Fuel alone is 544,222.28, and together these rows were 8.5% of all sales. 24,917 of the 275,889 baskets contained nothing else, so left in, they would have counted as visits and distorted total spend, basket value and visit counts.

We match non-merchandise on the exact department and commodity names, not on keywords. A keyword like MISC would remove real food (CRACKERS/MISC BKD FD), while matching only on department would miss 1,453 coupon rows that sit inside regular departments (for example GROCERY / COUPON/MISC ITEMS). Excluded rows are written to a file with their reason instead of being dropped silently.

Exact duplicate rows in coupon.csv (5,164). Pure duplicates. There were none in the transactions or the other tables.


What we kept on purpose
-----------------------

Rows with sales_value 0 and quantity above 0 (3,994 rows) are free or fully-couponed items. They are real purchases, so they stay and get is_zero_sales = 1.

Quantities above the 99.99th percentile (more than 23 units, 247 rows) are large but valid orders of real products. They stay and get is_qty_outlier = 1. After the exclusions the largest quantity is 144.

Demographics are not imputed. Only 801 of 2,500 households have them, and filling the other 1,699 with a made-up value would hide that coverage limit. Blank department or commodity names in the product table become UNKNOWN, and blank product sizes become NaN.

Households with 2 or fewer baskets (10 of them) are kept.


Other decisions
---------------

The original quantity_clean column was dropped. It was empty for 23,101 fuel rows, which made total_items and average items per visit wrong for 1,436 customers. Once fuel is excluded, quantity can be used as it is.

Customer-level features are not built here. Cleaning only fixes the transactions. Aggregation happens in the SQL view and in the EDA notebook, so there is one place where each feature is defined.

causal_data.csv is not used.


Checks
------

The script stops if any integrity check fails. All 13 pass: the row reconciliation above, every product_id, household_key and campaign reference exists in its parent table, no non-merchandise rows are left, no zero or negative quantity, no negative sales value, no duplicate transaction rows.

One thing for later steps: day is a relative index from 1 to 711, not a calendar date, and week_no is consistent with it.
