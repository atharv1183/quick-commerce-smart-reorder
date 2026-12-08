-- Top 20 most-reordered products ({{min_orders}} = minimum times ordered, to avoid tiny-sample noise).
SELECT
    p.product_name,
    d.department,
    COUNT(*)            AS times_ordered,
    SUM(op.reordered)   AS times_reordered,
    AVG(op.reordered)   AS reorder_rate
FROM op
JOIN products    p USING (product_id)
JOIN departments d USING (department_id)
GROUP BY p.product_name, d.department
HAVING COUNT(*) >= {{min_orders}}
ORDER BY times_reordered DESC
LIMIT 20;
