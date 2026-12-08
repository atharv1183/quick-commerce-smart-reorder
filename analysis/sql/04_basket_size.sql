-- Basket size (items per order).
WITH b AS (
    SELECT order_id, COUNT(*) AS items
    FROM op
    GROUP BY order_id
)
SELECT
    COUNT(*)                        AS orders,
    AVG(items)                      AS avg_items_per_order,
    MEDIAN(items)                   AS median_items_per_order,
    QUANTILE_CONT(items, 0.9)       AS p90_items_per_order
FROM b;
