-- Reorder rate by department: which categories are habitual (good Smart Reorder candidates)?
SELECT
    d.department,
    COUNT(*)          AS lines,
    AVG(op.reordered) AS reorder_rate
FROM op
JOIN products    p USING (product_id)
JOIN departments d USING (department_id)
GROUP BY d.department
ORDER BY reorder_rate DESC;
