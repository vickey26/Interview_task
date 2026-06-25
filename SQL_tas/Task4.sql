-- SQL Task 4 — Status Changes
-- Find products whose status changed from yesterday to today
SELECT 
    t.product_id,
    t.product_name,
    y.status AS old_status,
    t.status AS new_status
FROM products_today t
INNER JOIN products_yesterday y
    ON t.product_id = y.product_id
WHERE t.status != y.status
ORDER BY t.product_id;