# Monitoring and cost

CloudWatch log groups, pipeline alarms, and SNS alert topics are implemented in Terraform. The default data lake
uses 14-day Lambda/state/log retention, KMS encryption, lifecycle transition, and on-demand DynamoDB.

Cost controls:

- Redshift Serverless is optional and disabled by default.
- Athena bills by scanned bytes; partitioned Parquet reduces scan volume.
- Glue bills per running DPU second; G.1X and two workers are configurable.
- Lambda billing depends on memory and duration; the default timeout is 60 seconds.
- S3 lifecycle transitions reduce storage cost for historical Bronze data.
- SNS, CloudWatch logs, metrics, alarms, and API calls can generate costs.
