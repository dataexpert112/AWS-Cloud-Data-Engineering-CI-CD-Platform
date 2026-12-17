import sys
from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext


def main():
    args = getResolvedOptions(sys.argv, ["JOB_NAME", "CUSTOMER_PATH", "ORDER_PATH", "PRODUCT_PATH", "PAYMENT_PATH", "GOLD_PATH"])
    sc = SparkContext()
    glue = GlueContext(sc)
    spark = glue.spark_session
    job = Job(glue)
    job.init(args["JOB_NAME"], args)
    customers = spark.read.parquet(args["CUSTOMER_PATH"])
    orders = spark.read.parquet(args["ORDER_PATH"])
    payments = spark.read.parquet(args["PAYMENT_PATH"])
    sales = orders.join(customers, "customer_id", "left").join(payments, "order_id", "left")
    sales.registerTempTable("sales")
    daily = spark.sql("""
        SELECT cast(order_date AS date) order_date, year(order_date) year,
               month(order_date) month, count(DISTINCT order_id) order_count,
               sum(total_amount) gross_sales, sum(coalesce(payment_amount, cast(0 AS decimal(18,2)))) paid_sales
        FROM sales GROUP BY cast(order_date AS date), year(order_date), month(order_date)
    """)
    daily.write.mode("overwrite").partitionBy("year", "month").parquet(args["GOLD_PATH"] + "/sales")
    customer_metrics = spark.sql("""
        SELECT customer_id, count(DISTINCT order_id) lifetime_orders,
               sum(total_amount) lifetime_value
        FROM sales GROUP BY customer_id
    """)
    customer_metrics.write.mode("overwrite").parquet(args["GOLD_PATH"] + "/customers")
    job.commit()


if __name__ == "__main__":
    main()
