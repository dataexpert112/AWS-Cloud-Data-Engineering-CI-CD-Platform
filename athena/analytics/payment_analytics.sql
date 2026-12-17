SELECT payment_method, payment_status, count(*) AS transaction_count,
       sum(payment_amount) AS transaction_amount
FROM enterprise_silver.silver_payments
GROUP BY payment_method, payment_status
ORDER BY transaction_count DESC;
