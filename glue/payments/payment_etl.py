import sys
from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext


def main():
    args = getResolvedOptions(sys.argv, ["JOB_NAME", "BRONZE_PATH", "SILVER_PATH", "QUARANTINE_PATH", "ORDER_SILVER_PATH"])
    sc = SparkContext()
    glue = GlueContext(sc)
    spark = glue.spark_session
    job = Job(glue)
    job.init(args["JOB_NAME"], args)
    payments = spark.read.option("multiline", "true").json(args["BRONZE_PATH"])
    orders = spark.read.parquet(args["ORDER_SILVER_PATH"]).select("order_id", "total_amount")
    payments.createOrReplaceTempView("payments")
    orders.createOrReplaceTempView("orders")
    reconciled = spark.sql("""
        SELECT p.payment_id, p.order_id, upper(trim(p.payment_method)) payment_method,
               cast(p.payment_amount AS decimal(18,2)) payment_amount,
               upper(trim(p.payment_status)) payment_status,
               to_timestamp(p.transaction_date) transaction_date,
               CASE WHEN o.order_id IS NULL THEN 'missing_order'
                    WHEN cast(p.payment_amount AS decimal(18,2)) != o.total_amount THEN 'amount_mismatch'
                    ELSE NULL END reason
        FROM payments p LEFT JOIN orders o ON p.order_id = o.order_id
    """)
    reconciled.filter("reason IS NULL").drop("reason").write.mode("overwrite").parquet(args["SILVER_PATH"])
    reconciled.filter("reason IS NOT NULL").write.mode("overwrite").partitionBy("reason").parquet(args["QUARANTINE_PATH"])
    job.commit()


if __name__ == "__main__":
    main()
