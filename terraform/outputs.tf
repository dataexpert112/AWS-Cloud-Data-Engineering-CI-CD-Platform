output "data_lake_bucket" {
  value = aws_s3_bucket.data_lake.id
}

output "glue_databases" {
  value = ["enterprise_bronze", "enterprise_silver", "enterprise_gold"]
}

output "pipeline_state_machine_arn" {
  value = aws_sfn_state_machine.pipeline.arn
}

output "dynamodb_watermark_table" {
  value = aws_dynamodb_table.watermarks.name
}
