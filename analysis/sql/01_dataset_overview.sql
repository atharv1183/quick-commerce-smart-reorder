-- Dataset size: the numbers you can quote as "analysed N orders from M users".
SELECT
    (SELECT COUNT(DISTINCT user_id) FROM orders)        AS users,
    (SELECT COUNT(*) FROM orders)                       AS orders,
    (SELECT COUNT(DISTINCT order_id) FROM op)           AS orders_with_items,
    (SELECT COUNT(*) FROM op)                           AS order_lines,
    (SELECT COUNT(*) FROM products)                     AS products,
    (SELECT COUNT(DISTINCT product_id) FROM op)         AS products_ordered;
