CREATE TABLE dim_customer (
  customer_id VARCHAR(32) PRIMARY KEY,
  first_name VARCHAR(100),
  last_name VARCHAR(100),
  email VARCHAR(255),
  country VARCHAR(8)
) DISTSTYLE AUTO;

CREATE TABLE dim_product (
  product_id VARCHAR(32) PRIMARY KEY,
  product_name VARCHAR(255),
  category VARCHAR(100),
  brand VARCHAR(100),
  unit_price DECIMAL(18,2),
  cost_price DECIMAL(18,2)
) DISTSTYLE AUTO;

CREATE TABLE dim_date (
  date_key INTEGER PRIMARY KEY,
  calendar_date DATE,
  year INTEGER,
  quarter INTEGER,
  month INTEGER
) DISTSTYLE AUTO;

CREATE TABLE fact_orders (
  order_id VARCHAR(32) PRIMARY KEY,
  customer_id VARCHAR(32),
  order_date DATE,
  order_status VARCHAR(32),
  total_amount DECIMAL(18,2)
) DISTSTYLE KEY DISTKEY (customer_id);

CREATE TABLE fact_payments (
  payment_id VARCHAR(32) PRIMARY KEY,
  order_id VARCHAR(32),
  payment_method VARCHAR(32),
  payment_amount DECIMAL(18,2),
  payment_status VARCHAR(32),
  transaction_date TIMESTAMP
) DISTSTYLE KEY DISTKEY (order_id);

CREATE TABLE fact_sales (
  sales_id VARCHAR(64),
  order_id VARCHAR(32),
  product_id VARCHAR(32),
  customer_id VARCHAR(32),
  sales_date DATE,
  gross_sales DECIMAL(18,2),
  gross_profit DECIMAL(18,2)
) DISTSTYLE KEY DISTKEY (customer_id);
