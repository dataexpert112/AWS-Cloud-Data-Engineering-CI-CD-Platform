import sys
from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext


def main():
    args = getResolvedOptions(sys.argv, ["JOB_NAME", "BRONZE_PATH", "SILVER_PATH", "CUSTOMER_SILVER_PATH"])
    sc = SparkContext()
    glue = GlueContext(sc)
    spark = glue.spark_session
    job = Job(glue)
    job.init(args["JOB_NAME"], args)
    orders = spark.read.option("header", "true").option("inferSchema", "true").csv(args["BRONZE_PATH"])
    customers = spark.read.parquet(args["CUSTOMER_SILVER_PATH"]).select("customer_id")
    orders.createOrReplaceTempView("orders")
    customers.createOrReplaceTempView("customers")
    result = spark.sql("""
        WITH ranked AS (
          SELECT o.*, row_number() OVER (PARTITION BY order_id ORDER BY updated_at DESC) rn
          FROM orders o
        )
        SELECT r.order_id, r.customer_id, cast(r.order_date AS date) order_date,
               upper(replace(trim(r.order_status), ' ', '_')) order_status,
               cast(r.total_amount AS decimal(18,2)) total_amount,
               upper(replace(trim(r.payment_status), ' ', '_')) payment_status,
               to_timestamp(r.updated_at) updated_at
        FROM ranked r JOIN customers c ON r.customer_id = c.customer_id
        WHERE r.rn = 1 AND r.total_amount IS NOT NULL AND cast(r.total_amount AS decimal(18,2)) >= 0
    """)
    result.write.mode("overwrite").partitionBy("order_status").parquet(args["SILVER_PATH"])
    job.commit()


if __name__ == "__main__":
    main()
