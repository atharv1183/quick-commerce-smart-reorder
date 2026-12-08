-- Data for the clickable prototype: the "usual basket" of 200 users with 10+ past orders.
WITH su AS (
    SELECT user_id, COUNT(*) AS n_prior
    FROM orders
    WHERE eval_set = 'prior'
    GROUP BY user_id
    HAVING COUNT(*) >= 10
    ORDER BY user_id
    LIMIT 200
),
up AS (
    SELECT o.user_id, op.product_id, COUNT(*) AS times_bought
    FROM orders o
    JOIN su USING (user_id)
    JOIN op USING (order_id)
    WHERE o.eval_set = 'prior'
    GROUP BY o.user_id, op.product_id
)
SELECT
    up.user_id,
    su.n_prior                          AS past_orders,
    p.product_name,
    d.department,
    up.times_bought,
    up.times_bought * 1.0 / su.n_prior  AS buy_frequency
FROM up
JOIN su          USING (user_id)
JOIN products    p USING (product_id)
JOIN departments d USING (department_id)
WHERE up.times_bought * 1.0 / su.n_prior >= {{threshold}}
ORDER BY up.user_id, buy_frequency DESC;
