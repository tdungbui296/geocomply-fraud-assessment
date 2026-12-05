SELECT
    device_id,
    COUNT(DISTINCT customer) AS customer_count,
    COUNT(*) AS transaction_count
FROM transactions
WHERE device_id IS NOT NULL
GROUP BY device_id
HAVING COUNT(DISTINCT customer) > 1
ORDER BY customer_count DESC, device_id;
