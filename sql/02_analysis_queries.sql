-- Valid sales only: not cancelled, known customer, positive qty/price
CREATE VIEW IF NOT EXISTS v_sales AS
SELECT o.customer_id, o.invoice_no, o.invoice_date, i.stock_code,
       i.quantity, i.unit_price, i.quantity * i.unit_price AS revenue
FROM orders o JOIN order_items i USING (invoice_no)
WHERE o.is_cancelled = 0 AND o.customer_id IS NOT NULL
  AND i.quantity > 0 AND i.unit_price > 0;

-- Q1: overall KPIs
SELECT COUNT(DISTINCT customer_id) AS customers, COUNT(DISTINCT invoice_no) AS orders,
       ROUND(SUM(revenue),2) AS revenue,
       ROUND(SUM(revenue)/COUNT(DISTINCT invoice_no),2) AS avg_order_value
FROM v_sales;

-- Q2: monthly revenue trend
SELECT substr(invoice_date,1,7) AS month, ROUND(SUM(revenue),2) AS revenue
FROM v_sales GROUP BY month ORDER BY month;

-- Q3: RFM base table per customer
SELECT customer_id,
       CAST(julianday((SELECT MAX(invoice_date) FROM v_sales)) - julianday(MAX(invoice_date)) AS INT) + 1 AS recency_days,
       COUNT(DISTINCT invoice_no) AS frequency,
       ROUND(SUM(revenue),2)      AS monetary
FROM v_sales GROUP BY customer_id;

-- Q4: top 10 countries by revenue
SELECT c.country, ROUND(SUM(s.revenue),2) AS revenue
FROM v_sales s JOIN customers c USING (customer_id)
GROUP BY c.country ORDER BY revenue DESC LIMIT 10;

-- Q5: top 10 products
SELECT p.description, SUM(s.quantity) AS units, ROUND(SUM(s.revenue),2) AS revenue
FROM v_sales s JOIN products p USING (stock_code)
GROUP BY p.stock_code ORDER BY revenue DESC LIMIT 10;
