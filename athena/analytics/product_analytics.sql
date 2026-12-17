SELECT category,
       count(*) AS product_count,
       sum(unit_price - cost_price) AS estimated_profit
FROM enterprise_silver.silver_products
GROUP BY category
ORDER BY estimated_profit DESC;
