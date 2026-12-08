-- Basket size histogram (30 = "30 or more items").
WITH b AS (
    SELECT order_id, COUNT(*) AS items
    FROM op
    GROUP BY order_id
)
SELECT
    LEAST(items, 30) AS items_bucket,
    COUNT(*)         AS orders
FROM b
GROUP BY 1
ORDER BY 1;
