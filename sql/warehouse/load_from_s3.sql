COPY enterprise.public.fact_orders
FROM 's3://{{ data_lake_bucket }}/silver/orders/'
IAM_ROLE '{{ redshift_role_arn }}'
FORMAT AS PARQUET;

COPY enterprise.public.fact_payments
FROM 's3://{{ data_lake_bucket }}/silver/payments/'
IAM_ROLE '{{ redshift_role_arn }}'
FORMAT AS PARQUET;
