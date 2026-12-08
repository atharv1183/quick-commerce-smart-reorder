-- Drop-off point 1: how many users survive to each order-count milestone?
-- (Instacart users start at 4 orders, so milestones 1-4 are always 100%.)
WITH u AS (
    SELECT user_id, MAX(order_number) AS n_orders
    FROM orders
    GROUP BY user_id
),
m AS (
    SELECT UNNEST([4, 5, 10, 15, 20, 30, 50, 75, 100]) AS milestone
)
SELECT
    m.milestone,
    SUM(CASE WHEN u.n_orders >= m.milestone THEN 1 ELSE 0 END)      AS users_reaching,
    AVG(CASE WHEN u.n_orders >= m.milestone THEN 1.0 ELSE 0.0 END)  AS share_reaching
FROM m CROSS JOIN u
GROUP BY m.milestone
ORDER BY m.milestone;
