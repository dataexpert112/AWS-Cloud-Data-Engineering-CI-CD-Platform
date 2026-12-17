import sys
from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext


def main():
    args = getResolvedOptions(sys.argv, ["JOB_NAME", "BRONZE_PATH", "SILVER_PATH"])
    sc = SparkContext()
    glue = GlueContext(sc)
    spark = glue.spark_session
    job = Job(glue)
    job.init(args["JOB_NAME"], args)
    products = spark.read.option("header", "true").option("inferSchema", "true").csv(args["BRONZE_PATH"])
    products.createOrReplaceTempView("products")
    result = spark.sql("""
        WITH ranked AS (
          SELECT p.*, row_number() OVER (PARTITION BY product_id ORDER BY updated_at DESC) rn
          FROM products p
        )
        SELECT product_id, trim(product_name) product_name,
               initcap(trim(category)) category, trim(brand) brand,
               cast(unit_price AS decimal(18,2)) unit_price,
               cast(cost_price AS decimal(18,2)) cost_price,
               cast(stock_quantity AS int) stock_quantity, to_timestamp(updated_at) updated_at
        FROM ranked
        WHERE rn = 1 AND product_id IS NOT NULL AND unit_price IS NOT NULL
          AND cast(unit_price AS decimal(18,2)) >= 0
          AND cast(cost_price AS decimal(18,2)) >= 0
    """)
    result.write.mode("overwrite").partitionBy("category").parquet(args["SILVER_PATH"])
    job.commit()


if __name__ == "__main__":
    main()
