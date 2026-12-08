-- Order frequency.
-- NOTE: Instacart has no calendar dates, so true DAU/WAU cannot be computed.
-- We use (a) orders per user, (b) days between orders, and (c) the order
-- distribution by day-of-week/hour (file 02b) as the "activity" proxy.
-- days_since_prior_order is capped at 30 in the source data, so a value of 30
-- means "30 or more days" -> we treat it as a lapse signal.
WITH u AS (
    SELECT user_id, MAX(order_number) AS n_orders
    FROM orders
    GROUP BY user_id
),
g AS (
    SELECT days_since_prior_order AS gap
    FROM orders
    WHERE days_since_prior_order IS NOT NULL
)
SELECT
    (SELECT AVG(n_orders) FROM u)                                   AS avg_orders_per_user,
    (SELECT MEDIAN(n_orders) FROM u)                                AS median_orders_per_user,
    (SELECT AVG(gap) FROM g)                                        AS avg_days_between_orders,
    (SELECT MEDIAN(gap) FROM g)                                     AS median_days_between_orders,
    (SELECT AVG(CASE WHEN gap <= 7 THEN 1.0 ELSE 0.0 END) FROM g)   AS share_repeat_orders_within_7d,
    (SELECT AVG(CASE WHEN gap >= 30 THEN 1.0 ELSE 0.0 END) FROM g)  AS share_repeat_orders_after_30d_plus;
