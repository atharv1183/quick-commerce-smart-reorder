-- Drop-off point 2: at which order number do users most often lapse (30+ day gap)?
-- order_number is the order being placed; the gap is since the previous one.
-- 20 = "order 20 or later".
SELECT
    LEAST(order_number, 20)                                              AS order_number_bucket,
    COUNT(*)                                                             AS orders,
    AVG(CASE WHEN days_since_prior_order >= 30 THEN 1.0 ELSE 0.0 END)    AS lapse_rate_30d_plus,
    AVG(days_since_prior_order)                                          AS avg_gap_days
FROM orders
WHERE days_since_prior_order IS NOT NULL
GROUP BY 1
ORDER BY 1;
