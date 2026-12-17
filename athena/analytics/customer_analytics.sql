SELECT customer_id,
       count(DISTINCT order_id) AS order_count,
       sum(total_amount) AS lifetime_value
FROM enterprise_silver.silver_orders
GROUP BY customer_id
ORDER BY lifetime_value DESC;
