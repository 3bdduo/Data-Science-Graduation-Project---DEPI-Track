USE dunnhumby;

-- ========== Part A: Basic queries ==========

-- 1. Row counts per table
SELECT 'transaction_data' AS tbl, COUNT(*) AS n FROM transaction_data
UNION ALL SELECT 'households', COUNT(*) FROM households
UNION ALL SELECT 'product', COUNT(*) FROM product
UNION ALL SELECT 'hh_demographic', COUNT(*) FROM hh_demographic
UNION ALL SELECT 'campaign_desc', COUNT(*) FROM campaign_desc
UNION ALL SELECT 'campaign_table', COUNT(*) FROM campaign_table
UNION ALL SELECT 'coupon', COUNT(*) FROM coupon
UNION ALL SELECT 'coupon_redempt', COUNT(*) FROM coupon_redempt;

-- 2. Number of customers and baskets
SELECT COUNT(DISTINCT household_key) AS customers,
       COUNT(DISTINCT basket_id) AS baskets
FROM transaction_data;

-- 3. Time range of the data (days and weeks)
SELECT MIN(day) AS first_day, MAX(day) AS last_day,
       MIN(week_no) AS first_week, MAX(week_no) AS last_week
FROM transaction_data;

-- 4. Customers with and without demographics
SELECT COUNT(*) AS customers,
       SUM(age_desc IS NOT NULL) AS with_demographics
FROM customer_view;

-- 5. Top 10 departments by sales
SELECT p.department, ROUND(SUM(t.sales_value), 2) AS total_sales
FROM transaction_data t
JOIN product p ON t.product_id = p.product_id
GROUP BY p.department
ORDER BY total_sales DESC
LIMIT 10;

-- 6. Top 10 customers by spend
SELECT household_key, total_spend, total_transactions, recency
FROM customer_view
ORDER BY total_spend DESC
LIMIT 10;

-- 7. Data quality: zero-sales rows, and non-merchandise rows (must be 0 after cleaning)
SELECT SUM(t.is_zero_sales) AS zero_sales_rows,
       SUM(t.is_qty_outlier) AS quantity_outlier_rows,
       SUM(p.is_non_merch) AS non_merch_rows
FROM transaction_data t
JOIN product p ON t.product_id = p.product_id;

-- 8. Coupons redeemed per campaign
SELECT campaign, COUNT(*) AS redemptions
FROM coupon_redempt
GROUP BY campaign
ORDER BY redemptions DESC;

-- ========== Part B: Campaign analytics ==========

-- 9. Campaigns: type, length, and how many households received each one
SELECT cd.campaign, cd.description AS campaign_type,
       cd.start_day, cd.end_day, cd.duration_days,
       COUNT(DISTINCT ct.household_key) AS households_targeted
FROM campaign_desc cd
LEFT JOIN campaign_table ct ON cd.campaign = ct.campaign
GROUP BY cd.campaign, cd.description, cd.start_day, cd.end_day, cd.duration_days
ORDER BY cd.campaign;

-- 10. Redemptions by campaign type, and % of targeted households that redeemed
SELECT t.campaign_type,
       t.households_targeted,
       COALESCE(r.redemptions, 0)         AS redemptions,
       COALESCE(r.households_redeemed, 0) AS households_redeemed,
       ROUND(100 * COALESCE(r.households_redeemed, 0) / t.households_targeted, 1) AS redeemer_pct
FROM (
  SELECT cd.description AS campaign_type,
         COUNT(DISTINCT ct.household_key) AS households_targeted
  FROM campaign_table ct
  JOIN campaign_desc cd ON ct.campaign = cd.campaign
  GROUP BY cd.description
) t
LEFT JOIN (
  SELECT cd.description AS campaign_type,
         COUNT(*) AS redemptions,
         COUNT(DISTINCT cr.household_key) AS households_redeemed
  FROM coupon_redempt cr
  JOIN campaign_desc cd ON cr.campaign = cd.campaign
  GROUP BY cd.description
) r ON t.campaign_type = r.campaign_type
ORDER BY t.campaign_type;

-- 11. Spend inside vs outside campaigns
-- A household-day is "inside" when the day falls in the period of a campaign
-- that household received. The join is done once for all rows, then grouped.
SELECT CASE WHEN x.in_campaign = 1 THEN 'inside_campaign' ELSE 'outside_campaign' END AS period,
       COUNT(*)                  AS household_days,
       ROUND(SUM(x.spend), 2)    AS total_spend,
       ROUND(AVG(x.spend), 2)    AS avg_spend_per_household_day
FROM (
  SELECT d.household_key, d.day, d.spend,
         MAX(CASE WHEN cd.campaign IS NOT NULL THEN 1 ELSE 0 END) AS in_campaign
  FROM (
    SELECT household_key, day, SUM(sales_value) AS spend
    FROM transaction_data
    GROUP BY household_key, day
  ) d
  LEFT JOIN campaign_table ct ON ct.household_key = d.household_key
  LEFT JOIN campaign_desc cd ON cd.campaign = ct.campaign
                            AND d.day BETWEEN cd.start_day AND cd.end_day
  GROUP BY d.household_key, d.day, d.spend
) x
GROUP BY period;

-- 12. Average spend and recency: customers who redeemed coupons vs those who did not
SELECT CASE WHEN coupons_redeemed > 0 THEN 'redeemed' ELSE 'never_redeemed' END AS coupon_group,
       COUNT(*)                          AS customers,
       ROUND(AVG(total_spend), 2)        AS avg_spend,
       ROUND(AVG(total_transactions), 1) AS avg_transactions,
       ROUND(AVG(recency), 1)            AS avg_recency
FROM customer_view
GROUP BY coupon_group;
