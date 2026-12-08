-- In-cart behaviour: are reordered items added first?
-- If reorder rate is highest at cart positions 1-5, users "rebuild" their usual
-- basket before browsing -> direct evidence for a one-tap usual cart.
-- (25 = "position 25 or later". Excludes first orders.)
SELECT
    LEAST(op.add_to_cart_order, 25) AS cart_position,
    COUNT(*)                        AS lines,
    AVG(op.reordered)               AS reorder_rate
FROM op
JOIN orders USING (order_id)
WHERE orders.order_number > 1
GROUP BY 1
ORDER BY 1;
