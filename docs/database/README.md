Database
========

The cleaned CSV files are loaded into a MySQL database called dunnhumby. SQL is where the customer-level table is defined, and the notebooks read the exported result.


Tables
------

Eight tables: households (the master list of 2,500 customers), transaction_data (2,548,569 rows, one per product bought), product, hh_demographic (801 households), campaign_desc, campaign_table (who received which campaign), coupon and coupon_redempt.

Every table with a household_key points to households through a foreign key. transaction_data also points to product, and coupon points to product and campaign_desc. Without the households table, the demographics, campaign and redemption tables would not be linked to the transactions at all. transaction_data has a transaction_id primary key and coupon_redempt a redempt_id. There are indexes on (household_key, basket_id), (household_key, day), product_id and day, because the views and the campaign queries join on those columns constantly. The ER diagram is in db/er_diagram.png.

Demographic columns are NULL for the 1,699 customers without demographics.


customer_view
-------------

One row per customer. These are the columns and how they are calculated:

- total_spend: sum of sales_value.
- total_items: sum of quantity.
- total_transactions: number of distinct baskets, so one visit counts once.
- unique_products and active_days: distinct products and distinct days with a purchase.
- avg_basket_value and avg_items_per_transaction: spend and items divided by visits, 4 decimals.
- zero_sales_transactions: baskets whose total sales value is 0.
- last_purchase_day and recency: recency is the last day in the data minus the customer's last purchase day.
- total_coupon_discount and total_coupon_match_discount: sums of the discount columns, which are stored as negative numbers.
- coupons_redeemed and campaigns_received: from coupon_redempt and campaign_table, 0 when there are none.
- the seven demographic columns.


customer_department_view
------------------------

One row per customer with the percentage of their spend in six department groups: grocery, produce, meat (MEAT and MEAT-PCKGD), drug_gm, deli and other. The six columns add up to about 100. This view is only used to describe segments later.


Scripts and how to run them
---------------------------

Run scripts/clean_data.py first. Then copy db/config.example.py to db/config.py and set your MySQL password (config.py is gitignored). After that:

1. In MySQL run sql/00_create_tables.sql. It drops and recreates tables and views but not the whole database, so it is safe to repeat.
2. From the project root run python db/load_data.py. It refuses to load into a table that already has rows, so you cannot load twice by accident.
3. Run sql/01_keys.sql once. It fills households, adds indexes and the foreign keys.
4. Run sql/02_customer_view.sql and sql/04_department_view.sql, then sql/05_validation.sql.
5. Run python db/export_views.py. It writes data/exports/customer_view_sql.csv and customer_department_view.csv, which the EDA notebook reads. These two files are already in the repository.

sql/03_basic_queries.sql has 12 queries: row counts, time range, top departments and customers, coupons per campaign, and four campaign analytics queries (campaign types and reach, redemptions by campaign type, spend inside and outside campaigns, and coupon users against non-users). Query 11 is written as one join instead of a correlated subquery per household-day, which brings it down to about 1.3 seconds.

db/db_utils.py has two helpers that return the views as DataFrames.


Validation
----------

The scripts are written for MySQL, but we ran them on a SQLite copy of the cleaned data to test them. customer_view matches an independent pandas aggregation with zero difference on spend, items, baskets, products and active days. Expected values for each check in 05_validation.sql are in the comments next to the query.

Features that are not in the view (visits per week, active span, department entropy, discount ratio) are calculated in the EDA notebook, because they need the first purchase date or the full department split.
