SELECT COUNT(*) AS rows_loaded, COUNT(DISTINCT order_id) AS orders,
       COUNT(payment_id) AS payments, COUNT(*) - COUNT(payment_id) AS missing
FROM sales_data;

-- Remove the WHERE clause to check all 100,000 orders.
WITH audit AS (
    SELECT *, COALESCE(paid, 0) - COALESCE(refunded, 0)
       - CASE WHEN status = 'Delivered' THEN amount ELSE 0 END AS difference
    FROM sales_data
    WHERE order_date <= '2026-12-23'
), classified AS (
    SELECT *, CASE
        WHEN payment_id IS NULL THEN 'Missing Payment'
        WHEN status = 'Returned' AND difference > 0 THEN 'Refund Pending'
        WHEN difference < 0 THEN 'Underpaid'
        WHEN difference > 0 THEN 'Overpaid'
        ELSE 'Matched' END AS issue
    FROM audit
)
SELECT issue, COUNT(*) AS orders, SUM(difference) AS net_difference,
       SUM(ABS(difference)) AS absolute_difference
FROM classified GROUP BY issue ORDER BY issue;
