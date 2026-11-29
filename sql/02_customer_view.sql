USE dunnhumby;

-- customer_view: one row per customer (2,500).
-- Built on the cleaned transactions (non-merchandise rows already excluded).
CREATE OR REPLACE VIEW customer_view AS
SELECT
  a.household_key,

  -- Behavior features
  a.total_spend,
  a.total_items,
  a.total_transactions,
  a.unique_products,
  a.active_days,
  ROUND(a.total_spend / a.total_transactions, 4)  AS avg_basket_value,
  ROUND(a.total_items / a.total_transactions, 4)  AS avg_items_per_transaction,
  COALESCE(z.zero_sales_transactions, 0)          AS zero_sales_transactions,

  -- Recency: days between the customer's last purchase and the last day in the data
  a.last_purchase_day,
  m.max_day - a.last_purchase_day                 AS recency,

  -- Coupon features
  a.total_coupon_discount,
  a.total_coupon_match_discount,
  COALESCE(r.coupons_redeemed, 0)                 AS coupons_redeemed,

  -- Campaign features
  COALESCE(c.campaigns_received, 0)               AS campaigns_received,

  -- Demographics (NULL for the 1,699 customers without demographic data)
  h.age_desc, h.marital_status, h.income_desc, h.homeowner_desc,
  h.hh_comp_desc, h.household_size_desc, h.kid_category_desc
FROM (
  SELECT household_key,
         ROUND(SUM(sales_value), 2)         AS total_spend,
         SUM(quantity)                      AS total_items,
         COUNT(DISTINCT basket_id)          AS total_transactions,
         COUNT(DISTINCT product_id)         AS unique_products,
         COUNT(DISTINCT day)                AS active_days,
         MAX(day)                           AS last_purchase_day,
         ROUND(SUM(coupon_disc), 2)         AS total_coupon_discount,
         ROUND(SUM(coupon_match_disc), 2)   AS total_coupon_match_discount
  FROM transaction_data
  GROUP BY household_key
) a
CROSS JOIN (SELECT MAX(day) AS max_day FROM transaction_data) m
LEFT JOIN (
  -- number of baskets whose total sales value is 0
  SELECT household_key, SUM(basket_sales = 0) AS zero_sales_transactions
  FROM (
    SELECT household_key, basket_id, SUM(sales_value) AS basket_sales
    FROM transaction_data
    GROUP BY household_key, basket_id
  ) b
  GROUP BY household_key
) z ON a.household_key = z.household_key
LEFT JOIN (
  SELECT household_key, COUNT(*) AS coupons_redeemed
  FROM coupon_redempt
  GROUP BY household_key
) r ON a.household_key = r.household_key
LEFT JOIN (
  SELECT household_key, COUNT(DISTINCT campaign) AS campaigns_received
  FROM campaign_table
  GROUP BY household_key
) c ON a.household_key = c.household_key
LEFT JOIN hh_demographic h ON a.household_key = h.household_key;
