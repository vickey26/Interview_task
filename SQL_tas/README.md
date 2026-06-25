# SQL Task Solutions - README

## Overview
This directory contains SQL queries for comparing product data between two datasets: `products_today` and `products_yesterday`.

---

## 1. Why Different Join Approaches?

### Task 1 & 4: INNER JOIN
**Queries:** Price Changes, Status Changes
- **Why INNER JOIN?** We need products that exist in **both** tables to compare values
- Only products present in both datasets can have their price or status changed
- Products that are new or missing wouldn't have old values to compare against

### Task 2: LEFT JOIN with NULL Check
**Query:** New Products
- **Why LEFT JOIN?** We want all products from `products_today` and check if they exist in `products_yesterday`
- The `WHERE y.product_id IS NULL` condition identifies products with no match in yesterday's data
- Alternative: `NOT EXISTS` would work equally well and might be more efficient on large datasets

### Task 3: LEFT JOIN with NULL Check
**Query:** Missing Products
- **Why LEFT JOIN?** We want all products from `products_yesterday` and check if they exist in `products_today`
- The `WHERE t.product_id IS NULL` condition identifies products that have been removed
- Alternative: `NOT IN` or `NOT EXISTS` would work, but LEFT JOIN with NULL check is cleaner and handles NULLs better

**Alternative Approach (NOT EXISTS):**
```sql
-- This would work for Task 2:
SELECT t.product_id, t.product_name, t.price, t.status
FROM products_today t
WHERE NOT EXISTS (
    SELECT 1 FROM products_yesterday y WHERE y.product_id = t.product_id
);
```

---

## 2. If product_id Was Not Unique

If `product_id` had duplicates (multiple rows per product), the queries would:

### Current Behavior (Assuming Unique IDs):
- INNER JOINs match exactly one row
- LEFT JOINs match exactly one row
- Clean, predictable results

### With Non-Unique IDs:
- **INNER JOIN results would multiply**: A product appearing 2× in `products_today` and 3× in `products_yesterday` would produce 6 result rows (cartesian product)
- **For Tasks 1 & 4** (Price/Status Changes): Would get duplicate rows and unclear which version changed
- **For Tasks 2 & 3** (New/Missing Products): Could miss or misidentify products

### Solution:
```sql
-- Use aggregation to handle duplicates
SELECT t.product_id, t.product_name, 
       MAX(y.price) AS old_price,
       MAX(t.price) AS new_price
FROM products_today t
INNER JOIN products_yesterday y ON t.product_id = y.product_id
WHERE t.price != y.price
GROUP BY t.product_id, t.product_name
HAVING MAX(t.price) != MAX(y.price);
```

---

## 3. Issues if price or status Can Be NULL

### Scenario 1: NULL Values in Comparison
```sql
-- This query has a bug:
WHERE t.price != y.price
-- If t.price = 10 and y.price = NULL, the comparison returns NULL (not TRUE or FALSE)
-- Result: The row is NOT included (NULL comparisons are false)
-- Products with price going NULL → 10 would be missed!
```

### Scenario 2: Impact on Each Task

| Task | Issue | Impact |
|------|-------|--------|
| **Task 1** (Price Changes) | `NULL != NULL` returns NULL, not TRUE | Price changes involving NULL values are missed |
| **Task 2** (New Products) | No direct issue (uses IS NULL check) | NULL prices wouldn't prevent detection |
| **Task 3** (Missing Products) | No direct issue (uses IS NULL check) | NULL statuses wouldn't affect detection |
| **Task 4** (Status Changes) | `NULL != 'ACTIVE'` returns NULL, not TRUE | Status changes to/from NULL are missed |

### Solution: Use IS DISTINCT FROM (SQL Standard)
```sql
-- More robust comparison that handles NULLs
-- Task 1 fix:
WHERE t.price IS DISTINCT FROM y.price  -- Treats NULL as comparable value

-- Task 4 fix:
WHERE t.status IS DISTINCT FROM y.status
```

**Behavior of IS DISTINCT FROM:**
- `10 IS DISTINCT FROM NULL` → TRUE ✓
- `NULL IS DISTINCT FROM NULL` → FALSE ✓
- `10 IS DISTINCT FROM 10` → FALSE ✓

### Alternative: COALESCE (Less ideal but works)
```sql
-- Task 1 alternative:
WHERE COALESCE(t.price, -1) != COALESCE(y.price, -1)
-- Problem: Assumes -1 won't be a valid price; not foolproof
```

---

## Recommendations

1. **Add NOT NULL constraints** to `product_id`, `price`, and `status` columns if they should never be null
2. **Consider IS DISTINCT FROM** for price/status comparisons if NULL values are possible
3. **Test with NULL values** to ensure queries handle edge cases
4. **Ensure product_id is unique** with PRIMARY KEY constraint for reliable joins

