Data quality and cleaning report
================================

Dataset: Dunnhumby The Complete Journey, 2,500 households, days 1 to 711. The raw files are never modified. Cleaned files are in data/processed. This file is written by scripts/clean_data.py and is overwritten each time the script runs.


Cleaning steps
--------------

Row counts before and after each step (reports/cleaning_log.csv has the full log):

- product: 92,353 rows, no duplicate product_id.
- transactions: 2,595,732 rows loaded and typed. No exact duplicates.
- transactions, zero_quantity excluded: 14,466 rows (sales value 19.28). 2,581,266 left.
- transactions, non_merchandise excluded: 32,697 rows (sales value 681,624.17). 2,548,569 left.
- transactions, rows with zero sales value kept and flagged: 3,994.
- transactions, quantity above 23 kept and flagged: 247.
- demographics: 801 rows, no duplicates. Marital status codes A, B and U mapped to Married, Single and Unknown.
- campaign_desc: 30 campaigns, duration_days added.
- campaign_table: 7,208 rows, no duplicates.
- coupon: 124,548 rows, 5,164 exact duplicates dropped, 119,384 left.
- coupon_redempt: 2,318 rows, no duplicates.


Excluded rows
-------------

Excluded rows are not deleted. They are saved in data/processed/transactions_excluded.csv with the reason: non_merchandise (32,697 rows, 681,624.17) and zero_quantity (14,466 rows, 19.28).

Non-merchandise rows by department, with rows and sales value:

- KIOSK-GAS: 22,059 rows, 544,222.28
- MISC SALES TRAN: 5,993 rows, 119,960.04
- MISC. TRANS.: 2,292 rows, 10,678.69
- GROCERY: 1,318 rows, 4,564.23 (coupon lines inside a regular department)
- COUP/STR & MFG: 814 rows, 1,027.72
- AUTOMOTIVE: 61 rows, 451.66
- COSMETICS: 46 rows, 313.24
- DRUG GM: 13 rows, 185.20
- GM MERCH EXP: 46 rows, 101.10
- CNTRL/STORE SUP: 18 rows, 49.05
- POSTAL CENTER: 20 rows, 24.01
- PHARMACY SUPPLY: 6 rows, 16.92
- RX: 1 row, 12.00
- CHARITABLE CONT: 2 rows, 7.74
- MEAT-WHSE: 6 rows, 7.00
- PRODUCE: 1 row, 2.29
- ELECT &PLUMBING: 1 row, 1.00

Fuel is by far the biggest part, which is why leaving these rows in would have changed spend and visit counts so much.


Decisions
---------

- Quantity of 0: excluded, because there was no actual purchase.
- Non-merchandise products (fuel, coupons, store supplies, miscellaneous transactions): excluded. They are not customer purchases and they distort spend, basket size and frequency. They are matched on exact department and commodity names so real food is kept.
- Sales value 0 with quantity above 0: kept, with is_zero_sales = 1. Free or fully-couponed items are real purchases.
- Quantity above the 99.99th percentile: kept, with is_qty_outlier = 1. Large quantities of real products are valid, and the flag is there if someone wants to filter them.
- Exact duplicate coupon rows: dropped, pure duplicates.
- Blank department or commodity in product: set to UNKNOWN to avoid empty categories.
- Blank product size: set to NaN, it is missing in the source.
- Demographics for 801 of 2,500 households: kept as they are, no imputation. It is a real coverage limit, so demographics are used for profiling only.


Integrity checks
----------------

All of these pass:

- rows after de-duplication equal clean rows plus excluded rows
- every transactions.product_id exists in product
- no non-merchandise rows left in transactions
- no zero or negative quantity left
- no negative sales_value
- no duplicate rows in transactions
- demographics, campaign_table and coupon_redempt household_key values all exist in transactions
- campaign values in campaign_table, coupon and coupon_redempt exist in campaign_desc
- every coupon.product_id exists in product


Notes for the next steps
------------------------

- day is a relative index from 1 to 711, not a calendar date. week_no is consistent with day.
- Use quantity directly. There is no quantity_clean column.
- Households with 2 or fewer baskets: 10. They are kept.
- Demographics are available for 801 households only.
- causal_data.csv is not used.
