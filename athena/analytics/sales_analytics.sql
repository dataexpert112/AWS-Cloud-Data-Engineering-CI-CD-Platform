SELECT date_trunc('day', order_date) AS sales_day,
       count(*) AS order_count,
       sum(total_amount) AS revenue,
       avg(total_amount) AS average_order_value
FROM enterprise_silver.silver_orders
GROUP BY 1
ORDER BY 1;

SELECT date_trunc('month', order_date) AS sales_month,
       sum(total_amount) AS monthly_revenue
FROM enterprise_silver.silver_orders
GROUP BY 1
ORDER BY 1;
