USE dunnhumby;

-- Checks to run after the load and after 01, 02 and 04.
-- Expected values are written next to each query.

-- 1. Row count of transaction_data must equal the clean rows in reports/cleaning_log.csv
SELECT COUNT(*) AS transaction_rows FROM transaction_data;              -- 2548569

-- 2. Customers
SELECT COUNT(*) AS households FROM households;                          -- 2500
SELECT COUNT(*) AS customer_view_rows FROM customer_view;               -- 2500
SELECT COUNT(*) AS department_view_rows FROM customer_department_view;  -- 2500

-- 3. Demographics coverage
SELECT COUNT(*) AS households_with_demographics FROM hh_demographic;    -- 801

-- 4. No non-merchandise rows in the transactions (must be 0)
SELECT COUNT(*) AS non_merch_rows
FROM transaction_data t JOIN product p ON t.product_id = p.product_id
WHERE p.is_non_merch = 1;

-- 5. No missing values in the behavior columns of customer_view (all must be 0)
SELECT SUM(total_spend IS NULL)               AS null_total_spend,
       SUM(total_items IS NULL)               AS null_total_items,
       SUM(avg_basket_value IS NULL)          AS null_avg_basket_value,
       SUM(avg_items_per_transaction IS NULL) AS null_avg_items,
       SUM(recency IS NULL)                   AS null_recency
FROM customer_view;

-- 6. Department shares add up to about 100 (must return 0 rows)
SELECT household_key,
       grocery_pct + produce_pct + meat_pct + drug_gm_pct + deli_pct + other_pct AS total_pct
FROM customer_department_view
WHERE ABS(grocery_pct + produce_pct + meat_pct + drug_gm_pct + deli_pct + other_pct - 100) > 0.1;

-- 7. Customer_view spend must equal the sum of transaction sales (must be 0 difference)
SELECT ROUND((SELECT SUM(total_spend) FROM customer_view) - (SELECT SUM(sales_value) FROM transaction_data), 2) AS spend_difference;
