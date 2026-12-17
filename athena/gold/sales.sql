CREATE EXTERNAL TABLE IF NOT EXISTS enterprise_gold.gold_sales (
  order_date date,
  order_count bigint,
  gross_sales decimal(18,2),
  paid_sales decimal(18,2)
)
PARTITIONED BY (year int, month int)
STORED AS PARQUET
LOCATION 's3://${DATA_LAKE_BUCKET}/gold/sales/';

SELECT order_date, sum(gross_sales) AS revenue
FROM enterprise_gold.gold_sales
WHERE year = 2026 AND month = 12
GROUP BY order_date
ORDER BY order_date;
