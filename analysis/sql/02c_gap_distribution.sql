-- Distribution of days between consecutive orders (30 = "30 or more").
SELECT
    CAST(days_since_prior_order AS INTEGER) AS gap_days,
    COUNT(*)                                AS orders
FROM orders
WHERE days_since_prior_order IS NOT NULL
GROUP BY 1
ORDER BY 1;
