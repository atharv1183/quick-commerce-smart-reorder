-- Repeat behaviour.
-- CAVEAT: Instacart only includes users with 4+ orders, so "% users who order
-- again" is 100% by construction. Don't quote it. The useful repeat metrics are
-- item-level and order-level: how much of each basket is stuff the user bought before.
-- First orders are excluded (nothing can be a reorder on order #1).
WITH o AS (
    SELECT
        op.order_id,
        COUNT(*)          AS items,
        SUM(op.reordered) AS reordered_items
    FROM op
    JOIN orders USING (order_id)
    WHERE orders.order_number > 1
    GROUP BY op.order_id
)
SELECT
    COUNT(*)                                                                   AS orders_considered,
    SUM(reordered_items) * 1.0 / SUM(items)                                    AS line_reorder_rate,
    AVG(CASE WHEN reordered_items >= 1 THEN 1.0 ELSE 0.0 END)                  AS share_orders_any_reorder,
    AVG(CASE WHEN reordered_items * 1.0 / items >= 0.5 THEN 1.0 ELSE 0.0 END)  AS share_orders_majority_reorder,
    AVG(CASE WHEN reordered_items = items THEN 1.0 ELSE 0.0 END)               AS share_orders_all_reorder
FROM o;
