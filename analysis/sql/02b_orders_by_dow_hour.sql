-- Activity proxy (stand-in for DAU): when do orders happen?
-- order_dow is 0-6 (Instacart does not document which day 0 is; say "day 0", not "Sunday").
SELECT
    order_dow,
    order_hour_of_day,
    COUNT(*) AS orders
FROM orders
GROUP BY order_dow, order_hour_of_day
ORDER BY order_dow, order_hour_of_day;
