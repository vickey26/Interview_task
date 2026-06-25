-- SQL Task 1 — Price Changes
-- Find products whose price changed from yesterday to today
SELECT 
    t.product_id,
    t.product_name,
    y.price AS old_price,
    t.price AS new_price
FROM products_today t
INNER JOIN products_yesterday y
    ON t.product_id = y.product_id
WHERE t.price != y.price
ORDER BY t.product_id;