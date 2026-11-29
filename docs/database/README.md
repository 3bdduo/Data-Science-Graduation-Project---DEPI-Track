# Database

MySQL database `dunnhumby`, loaded from the cleaned CSV files in `data/processed/`.

## Files

| File | Purpose |
|---|---|
| `sql/00_create_tables.sql` | Creates the database and the 8 tables. Drops and recreates the tables and views, not the whole database |
| `db/load_data.py` | Loads the 7 cleaned CSV files. Stops if a table already has rows |
| `sql/01_keys.sql` | Fills `households`, creates indexes and foreign keys. Run once |
| `sql/02_customer_view.sql` | `customer_view`: one row per customer |
| `sql/03_basic_queries.sql` | Basic queries (1-8) and campaign analytics (9-12) |
| `sql/04_department_view.sql` | `customer_department_view`: share of spend per department group |
| `sql/05_validation.sql` | Checks with the expected values |
| `db/db_utils.py` | `load_data()` and `load_department_view()` return the views as DataFrames |
| `db/export_views.py` | Writes the two views to `data/exports/` |
| `db/config.example.py` | Copy to `db/config.py` and set the MySQL password |
| `db/er_diagram.png` | ER diagram |

## How to run
1. Run `scripts/clean_data.py` (data cleaning) so `data/processed/` is filled.
2. Copy `db/config.example.py` to `db/config.py` and set the password.
3. In MySQL, run `sql/00_create_tables.sql`.
4. From the project root: `python db/load_data.py`
5. In MySQL, run `sql/01_keys.sql`, `sql/02_customer_view.sql`, `sql/04_department_view.sql`, then `sql/05_validation.sql`.
6. From the project root: `python db/export_views.py` (writes `data/exports/customer_view_sql.csv` and `customer_department_view.csv`).

To load again, run step 3 first.

## Tables

| Table | Description |
|---|---|
| households | Master customer table (2,500), primary key `household_key` |
| transaction_data | One row per product purchased (2,548,569), primary key `transaction_id` |
| product | Product details, with `is_non_merch` |
| hh_demographic | Demographics for 801 households |
| campaign_desc | Campaigns (start and end day) |
| campaign_table | Which households received which campaign |
| coupon | Coupons per campaign and product |
| coupon_redempt | Coupons redeemed by households |

`household_key` in transaction_data, hh_demographic, campaign_table and coupon_redempt references `households`. Demographics exist for 801 of 2,500 households, so the demographic columns in `customer_view` are NULL for the rest.

## Data dictionary: customer_view
One row per customer (2,500).

| Column | Meaning |
|---|---|
| household_key | Customer ID |
| total_spend | Total amount spent |
| total_items | Total quantity bought |
| total_transactions | Number of visits (distinct baskets) |
| unique_products | Number of distinct products bought |
| active_days | Number of distinct days with a purchase |
| avg_basket_value | total_spend / total_transactions |
| avg_items_per_transaction | total_items / total_transactions |
| zero_sales_transactions | Baskets with total sales = 0 |
| last_purchase_day | Day number of the last purchase |
| recency | Days between the last purchase and the last day in the data |
| total_coupon_discount | Sum of coupon_disc (negative values) |
| total_coupon_match_discount | Sum of coupon_match_disc (negative values) |
| coupons_redeemed | Number of coupons redeemed |
| campaigns_received | Number of campaigns the customer was targeted by |
| age_desc, marital_status, income_desc, homeowner_desc, hh_comp_desc, household_size_desc, kid_category_desc | Demographics (NULL when not available) |

## Data dictionary: customer_department_view
One row per customer. Each column is the percentage of the customer's spend in that department group. The six columns add up to about 100.

| Column | Meaning |
|---|---|
| grocery_pct | GROCERY |
| produce_pct | PRODUCE |
| meat_pct | MEAT and MEAT-PCKGD |
| drug_gm_pct | DRUG GM |
| deli_pct | DELI |
| other_pct | All other departments |

## Checks
The view SQL and the queries were run on a SQLite copy of the cleaned data (the scripts themselves are written for MySQL). `customer_view` matches an independent pandas aggregation with zero difference on spend, items, baskets, products and active days. Expected values for `05_validation.sql` are in the comments next to each query.

## Changes from the previous version
1. The tables are rebuilt on the corrected cleaned data (non-merchandise rows excluded). `total_items` has no missing values now; the note about 1,436 customers with an incomplete `total_items` no longer applies.
2. Added the `households` table and foreign keys from every table that has `household_key`. Before this, hh_demographic, campaign_table and coupon_redempt were not linked to the transactions.
3. Added primary keys to `transaction_data` (`transaction_id`) and `coupon_redempt` (`redempt_id`).
4. Added indexes on `(household_key, basket_id)`, `(household_key, day)`, `product_id`, `day` and on `coupon_redempt`.
5. `00_create_tables.sql` no longer runs `DROP DATABASE`.
6. `load_data.py` refuses to load into tables that already have rows.
7. Query 11 (spend inside vs outside campaigns) was rewritten as one join instead of a correlated EXISTS per household-day. It returns the same result and runs in about 1.3 seconds on the SQLite copy.
8. `quantity_clean` is no longer used. `customer_view` uses `quantity`.
9. `recency` uses a one-row join for the last day instead of a subquery repeated per row. `avg_basket_value` and `avg_items_per_transaction` keep 4 decimals.
10. Removed the README sentence telling K-Means to use all behavior columns from `total_spend` to `campaigns_received`. Several of them are correlated at 0.9 or more. The feature choice is in `docs/eda_features/README.md`.
11. Added `05_validation.sql`, `config.example.py` and `export_views.py`. The ER diagram was redrawn for the new schema.
