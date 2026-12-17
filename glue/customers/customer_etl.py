import sys

from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext


def main():
    args = getResolvedOptions(sys.argv, ["JOB_NAME", "BRONZE_PATH", "SILVER_PATH"])
    spark_context = SparkContext()
    glue_context = GlueContext(spark_context)
    spark = glue_context.spark_session
    job = Job(glue_context)
    job.init(args["JOB_NAME"], args)

    source = spark.read.option("header", "true").option("inferSchema", "true").csv(args["BRONZE_PATH"])
    source.createOrReplaceTempView("customers")
    result = spark.sql("""
        SELECT customer_id, trim(first_name) AS first_name, trim(last_name) AS last_name,
               lower(trim(email)) AS email, trim(city) AS city, upper(trim(state)) AS state,
               upper(trim(country)) AS country, cast(registration_date AS date) AS registration_date,
               to_timestamp(updated_at) AS updated_at
        FROM (
            SELECT *, row_number() OVER (PARTITION BY customer_id ORDER BY updated_at DESC) AS rn
            FROM customers
        ) WHERE rn = 1 AND customer_id IS NOT NULL
          AND email RLIKE '^[^@]+@[^@]+\\.[^@]+$'
    """)
    result.write.mode("overwrite").partitionBy("country").parquet(args["SILVER_PATH"])
    job.commit()


if __name__ == "__main__":
    main()
