-- Zippto Night Owl: SQL for the 12 questions (SQLite)
-- Tables: orders (cleaned delivered orders), raw_orders (original file), experiment (user groups)
-- Since launch = time >= '2026-09-28'. Night = hour < 4.

-- Q1. Delivered orders after cleaning
SELECT COUNT(*) AS delivered_orders
FROM orders;

-- Q2. Net GMV by city since launch, ranked
SELECT city, ROUND(SUM(gmv - refund_amount), 2) AS net_gmv
FROM orders
WHERE time >= '2026-09-28'
GROUP BY city
ORDER BY net_gmv DESC;

-- Q3. Night share of orders since launch (%)
SELECT ROUND(100.0 * SUM(hour < 4) / COUNT(*), 2) AS night_share_pct
FROM orders
WHERE time >= '2026-09-28';

-- Q4. AOV of night and day orders since launch
SELECT CASE WHEN hour < 4 THEN 'Night' ELSE 'Day' END AS band,
       ROUND(AVG(gmv), 2) AS aov
FROM orders
WHERE time >= '2026-09-28'
GROUP BY band;

-- Q5. On-time % for night and day orders since launch
SELECT CASE WHEN hour < 4 THEN 'Night' ELSE 'Day' END AS band,
       ROUND(100.0 * AVG(on_time), 2) AS on_time_pct
FROM orders
WHERE time >= '2026-09-28'
GROUP BY band;

-- Q6. Contribution margin per order since launch
-- night store cost = 16 stores x 56 nights x 2300 = 2,060,800
SELECT 'Night' AS band,
       ROUND((SUM(profit_before_store) - 2060800) / COUNT(*), 2) AS margin_per_order
FROM orders
WHERE time >= '2026-09-28' AND hour < 4
UNION ALL
SELECT 'Day',
       ROUND(SUM(profit_before_store) / COUNT(*), 2)
FROM orders
WHERE time >= '2026-09-28' AND hour >= 4;

-- Q7. Night margin per order by city (most negative first)
-- each city has 4 night stores x 56 nights x 2300 = 515,200 of store cost
SELECT city,
       ROUND((SUM(profit_before_store) - 515200) / COUNT(*), 2) AS margin_per_night_order
FROM orders
WHERE time >= '2026-09-28' AND hour < 4
GROUP BY city
ORDER BY margin_per_night_order;

-- Q8. Night repeat rate
SELECT ROUND(100.0 * SUM(night_orders >= 2) / COUNT(*), 2) AS night_repeat_rate_pct
FROM (SELECT customer_id, COUNT(*) AS night_orders
      FROM orders
      WHERE time >= '2026-09-28' AND hour < 4
      GROUP BY customer_id);

-- Q9. Refund rate (refunded GMV as % of GMV)
SELECT CASE WHEN hour < 4 THEN 'Night' ELSE 'Day' END AS band,
       ROUND(100.0 * SUM(refund_amount) / SUM(gmv), 2) AS refund_rate_pct
FROM orders
WHERE time >= '2026-09-28'
GROUP BY band;

-- Q10. Duplicate order rows removed
SELECT COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_rows
FROM raw_orders;

-- Q11. Raw rows with UTC timestamps
SELECT COUNT(*) AS utc_rows
FROM raw_orders
WHERE created_at LIKE '%Z';

-- Q12. Night orders per assigned user by experiment group
SELECT u.experiment_group, u.users, n.night_orders,
       ROUND(1.0 * n.night_orders / u.users, 4) AS night_orders_per_user
FROM (SELECT experiment_group, COUNT(*) AS users
      FROM experiment GROUP BY experiment_group) AS u
JOIN (SELECT experiment_group, COUNT(*) AS night_orders
      FROM orders
      WHERE time >= '2026-09-28' AND hour < 4
      GROUP BY experiment_group) AS n
  ON u.experiment_group = n.experiment_group;

