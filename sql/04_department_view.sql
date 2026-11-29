USE dunnhumby;

-- Share of each customer's spend per department group.
-- Non-merchandise products are excluded in the cleaning step, so they do not appear here.
CREATE OR REPLACE VIEW customer_department_view AS
SELECT
  t.household_key,
  ROUND(100 * SUM(CASE WHEN p.department = 'GROCERY' THEN t.sales_value ELSE 0 END) / SUM(t.sales_value), 2) AS grocery_pct,
  ROUND(100 * SUM(CASE WHEN p.department = 'PRODUCE' THEN t.sales_value ELSE 0 END) / SUM(t.sales_value), 2) AS produce_pct,
  ROUND(100 * SUM(CASE WHEN p.department IN ('MEAT', 'MEAT-PCKGD') THEN t.sales_value ELSE 0 END) / SUM(t.sales_value), 2) AS meat_pct,
  ROUND(100 * SUM(CASE WHEN p.department = 'DRUG GM' THEN t.sales_value ELSE 0 END) / SUM(t.sales_value), 2) AS drug_gm_pct,
  ROUND(100 * SUM(CASE WHEN p.department = 'DELI' THEN t.sales_value ELSE 0 END) / SUM(t.sales_value), 2) AS deli_pct,
  ROUND(100 * SUM(CASE WHEN p.department NOT IN ('GROCERY', 'PRODUCE', 'MEAT', 'MEAT-PCKGD', 'DRUG GM', 'DELI') THEN t.sales_value ELSE 0 END) / SUM(t.sales_value), 2) AS other_pct
FROM transaction_data t
JOIN product p ON t.product_id = p.product_id
GROUP BY t.household_key;
