data "aws_caller_identity" "current" {}
data "aws_partition" "current" {}

locals {
  name_prefix = "${var.project_name}-${var.environment}"
}

resource "aws_s3_bucket" "data_lake" {
  bucket = "${local.name_prefix}-${data.aws_caller_identity.current.account_id}"
}

resource "aws_s3_bucket_public_access_block" "data_lake" {
  bucket                  = aws_s3_bucket.data_lake.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "data_lake" {
  bucket = aws_s3_bucket.data_lake.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_kms_key" "data" {
  description             = "KMS key for enterprise data lake"
  deletion_window_in_days = 30
  enable_key_rotation     = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "data_lake" {
  bucket = aws_s3_bucket.data_lake.id
  rule {
    apply_server_side_encryption_by_default {
      kms_master_key_id = aws_kms_key.data.arn
      sse_algorithm     = "aws:kms"
    }
    bucket_key_enabled = true
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "data_lake" {
  bucket = aws_s3_bucket.data_lake.id
  rule {
    id     = "bronze-transition"
    status = "Enabled"
    filter { prefix = "bronze/" }
    transition {
      days          = 90
      storage_class = "STANDARD_IA"
    }
    transition {
      days          = 365
      storage_class = "GLACIER"
    }
  }
  rule {
    id     = "noncurrent-versions"
    status = "Enabled"
    filter {}
    noncurrent_version_expiration { noncurrent_days = 90 }
  }
}

resource "aws_glue_catalog_database" "bronze" {
  name        = "enterprise_bronze"
  description = "Raw ingestion catalog"
}

resource "aws_glue_catalog_database" "silver" {
  name        = "enterprise_silver"
  description = "Cleansed Parquet catalog"
}

resource "aws_glue_catalog_database" "gold" {
  name        = "enterprise_gold"
  description = "Analytics-ready catalog"
}

resource "aws_iam_role" "glue" {
  name = "${local.name_prefix}-glue-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = { Service = "glue.amazonaws.com" }
      Action = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "glue" {
  name = "glue-data-access"
  role = aws_iam_role.glue.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:ListBucket"], Resource = [aws_s3_bucket.data_lake.arn, "${aws_s3_bucket.data_lake.arn}/*"] },
      { Effect = "Allow", Action = ["glue:*Catalog*"], Resource = "*" },
      { Effect = "Allow", Action = ["logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents"], Resource = "*" },
      { Effect = "Allow", Action = ["kms:Encrypt", "kms:Decrypt", "kms:GenerateDataKey"], Resource = aws_kms_key.data.arn }
    ]
  })
}

locals {
  glue_jobs = {
    customer = "enterprise-customer-etl"
    order = "enterprise-order-etl"
    product = "enterprise-product-etl"
    payment = "enterprise-payment-etl"
    gold = "enterprise-gold-etl"
  }
}

resource "aws_glue_job" "jobs" {
  for_each = local.glue_jobs
  name     = "${local.name_prefix}-${each.value}"
  role_arn = aws_iam_role.glue.arn
  glue_version = "4.0"
  worker_type = "G.1X"
  number_of_workers = 2
  command {
    name            = "glueetl"
    python_version  = "3"
    script_location = "s3://${aws_s3_bucket.data_lake.id}/scripts/glue/${each.key}/${each.key}_etl.py"
  }
  default_arguments = {
    "--enable-metrics" = "true"
    "--enable-continuous-cloudwatch-log" = "true"
  }
}

resource "aws_dynamodb_table" "watermarks" {
  name         = "${local.name_prefix}-watermarks"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "source"
  attribute {
    name = "source"
    type = "S"
  }
  point_in_time_recovery { enabled = true }
  server_side_encryption { enabled = true }
}

resource "aws_sns_topic" "pipeline_alerts" {
  name              = "${local.name_prefix}-pipeline-alerts"
  kms_master_key_id = aws_kms_key.data.id
}

resource "aws_cloudwatch_log_group" "lambda" {
  for_each          = toset(["ingestion", "validation", "status", "notifications"])
  name              = "/aws/lambda/${local.name_prefix}-${each.key}"
  retention_in_days = 14
  kms_key_id        = aws_kms_key.data.arn
}

resource "aws_iam_role" "lambda" {
  name = "${local.name_prefix}-lambda-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
      Action = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "lambda" {
  name = "lambda-least-privilege"
  role = aws_iam_role.lambda.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents"], Resource = "*" },
      { Effect = "Allow", Action = ["cloudwatch:PutMetricData"], Resource = "*" },
      { Effect = "Allow", Action = ["dynamodb:GetItem", "dynamodb:PutItem", "dynamodb:UpdateItem"], Resource = aws_dynamodb_table.watermarks.arn },
      { Effect = "Allow", Action = ["sns:Publish"], Resource = aws_sns_topic.pipeline_alerts.arn },
      { Effect = "Allow", Action = ["s3:GetObject"], Resource = "${aws_s3_bucket.data_lake.arn}/*" }
    ]
  })
}

locals {
  lambda_functions = {
    ingestion     = "aws/lambda/ingestion/handler.py"
    validation    = "aws/lambda/validation/handler.py"
    status        = "aws/lambda/status/handler.py"
    notifications = "aws/lambda/notifications/handler.py"
  }
}

resource "aws_lambda_function" "handlers" {
  for_each         = local.lambda_functions
  function_name    = "${local.name_prefix}-${each.key}"
  role             = aws_iam_role.lambda.arn
  handler          = "handler.handler"
  runtime          = "python3.11"
  filename         = "${path.module}/../../build/${each.key}.zip"
  source_code_hash = filebase64sha256("${path.module}/../../build/${each.key}.zip")
  timeout          = 60
  memory_size      = 256
  kms_key_arn      = aws_kms_key.data.arn
  environment {
    variables = {
      DATA_LAKE_BUCKET = aws_s3_bucket.data_lake.id
      ENVIRONMENT      = var.environment
      ALERT_TOPIC_ARN  = aws_sns_topic.pipeline_alerts.arn
    }
  }
  depends_on = [aws_cloudwatch_log_group.lambda]
}

resource "aws_iam_role" "step_functions" {
  name = "${local.name_prefix}-step-functions-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = { Service = "states.amazonaws.com" }
      Action = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "step_functions" {
  name = "step-functions-execution"
  role = aws_iam_role.step_functions.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["lambda:InvokeFunction"], Resource = [for function in aws_lambda_function.handlers : function.arn] },
      { Effect = "Allow", Action = ["glue:StartJobRun", "glue:GetJobRun", "glue:GetJobs"], Resource = "*" },
      { Effect = "Allow", Action = ["logs:CreateLogDelivery", "logs:GetLogDelivery", "logs:UpdateLogDelivery", "logs:DeleteLogDelivery", "logs:ListLogDeliveries", "logs:PutResourcePolicy", "logs:DescribeResourcePolicies", "logs:DescribeLogGroups"], Resource = "*" }
    ]
  })
}

resource "aws_sfn_state_machine" "pipeline" {
  name     = "${local.name_prefix}-pipeline"
  role_arn = aws_iam_role.step_functions.arn
  definition = templatefile("${path.module}/../step_functions/definitions/pipeline.asl.json", {})
  logging_configuration {
    log_destination        = "${aws_cloudwatch_log_group.step_functions.arn}:*"
    include_execution_data = true
    level                  = "ERROR"
  }
  tracing_configuration { enabled = true }
}

resource "aws_cloudwatch_log_group" "step_functions" {
  name              = "/aws/vendedlogs/states/${local.name_prefix}-pipeline"
  retention_in_days = 14
  kms_key_id        = aws_kms_key.data.arn
}

resource "aws_cloudwatch_metric_alarm" "glue_failures" {
  alarm_name          = "${local.name_prefix}-glue-job-failures"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 1
  metric_name         = "glue.driver.aggregate.numFailedTasks"
  namespace           = "Glue"
  period              = 300
  statistic           = "Maximum"
  threshold           = 0
  alarm_description   = "One or more Glue tasks failed"
  alarm_actions       = [aws_sns_topic.pipeline_alerts.arn]
}

resource "aws_athena_workgroup" "analytics" {
  name = "${local.name_prefix}-analytics"
  configuration {
    enforce_workgroup_configuration = true
    publish_cloudwatch_metrics_enabled = true
    result_configuration {
      output_location = "s3://${aws_s3_bucket.data_lake.id}/athena-results/"
      encryption_configuration {
        encryption_option = "SSE_KMS"
        kms_key_arn       = aws_kms_key.data.arn
      }
    }
  }
}

resource "aws_cloudwatch_event_rule" "daily_pipeline" {
  name                = "${local.name_prefix}-daily-pipeline"
  description         = "Start the daily medallion pipeline"
  schedule_expression = "cron(0 5 * * ? *)"
}

resource "aws_cloudwatch_event_target" "daily_pipeline" {
  rule      = aws_cloudwatch_event_rule.daily_pipeline.name
  target_id = "StepFunctionsPipeline"
  arn       = aws_sfn_state_machine.pipeline.arn
  role_arn  = aws_iam_role.eventbridge.arn
  input = jsonencode({
    customerJob         = "${local.name_prefix}-enterprise-customer-etl"
    orderJob            = "${local.name_prefix}-enterprise-order-etl"
    productJob          = "${local.name_prefix}-enterprise-product-etl"
    paymentJob          = "${local.name_prefix}-enterprise-payment-etl"
    goldJob             = "${local.name_prefix}-enterprise-gold-etl"
    qualityValidatorFunction = aws_lambda_function.handlers["validation"].function_name
    statusFunction      = aws_lambda_function.handlers["status"].function_name
    notificationFunction = aws_lambda_function.handlers["notifications"].function_name
  })
}

resource "aws_iam_role" "eventbridge" {
  name = "${local.name_prefix}-eventbridge-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = { Service = "events.amazonaws.com" }
      Action = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "eventbridge" {
  name = "eventbridge-start-pipeline"
  role = aws_iam_role.eventbridge.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Action = "states:StartExecution"
      Resource = aws_sfn_state_machine.pipeline.arn
    }]
  })
}

resource "aws_glue_crawler" "bronze" {
  for_each = toset(["customers", "orders", "products", "payments", "inventory"])
  name          = "${local.name_prefix}-bronze-${each.key}"
  database_name = aws_glue_catalog_database.bronze.name
  role          = aws_iam_role.glue.arn
  schedule      = "cron(0 */6 * * ? *)"
  s3_target {
    path = "s3://${aws_s3_bucket.data_lake.id}/bronze/${each.key}/"
  }
  schema_change_policy {
    update_behavior = "UPDATE_IN_DATABASE"
    delete_behavior = "LOG"
  }
}

resource "aws_s3_bucket_notification" "ingestion" {
  bucket = aws_s3_bucket.data_lake.id
  lambda_function {
    lambda_function_arn = aws_lambda_function.handlers["ingestion"].arn
    events              = ["s3:ObjectCreated:*"]
    filter_prefix       = "bronze/"
  }
  depends_on = [aws_lambda_permission.s3]
}

resource "aws_lambda_permission" "s3" {
  statement_id  = "AllowS3Invoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.handlers["ingestion"].function_name
  principal     = "s3.amazonaws.com"
  source_arn    = aws_s3_bucket.data_lake.arn
}

data "tls_certificate" "github" {
  url = "https://token.actions.githubusercontent.com"
}

resource "aws_iam_openid_connect_provider" "github" {
  url             = "https://token.actions.githubusercontent.com"
  client_id_list  = ["sts.amazonaws.com"]
  thumbprint_list = [data.tls_certificate.github.certificates[0].sha1_fingerprint]
}

resource "aws_iam_role" "github_deploy" {
  name = "${local.name_prefix}-github-deploy"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = { Federated = aws_iam_openid_connect_provider.github.arn }
      Action = "sts:AssumeRoleWithWebIdentity"
      Condition = {
        StringEquals = {
          "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com"
        }
        StringLike = {
          "token.actions.githubusercontent.com:sub" = "repo:${var.github_repository}:*"
        }
      }
    }]
  })
}

resource "aws_s3_bucket_policy" "data_lake" {
  bucket = aws_s3_bucket.data_lake.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid = "DenyUnencryptedTransport"
        Effect = "Deny"
        Principal = "*"
        Action = "s3:*"
        Resource = [aws_s3_bucket.data_lake.arn, "${aws_s3_bucket.data_lake.arn}/*"]
        Condition = { Bool = { "aws:SecureTransport" = "false" } }
      },
      {
        Sid = "DenyIncorrectEncryptionHeader"
        Effect = "Deny"
        Principal = "*"
        Action = "s3:PutObject"
        Resource = "${aws_s3_bucket.data_lake.arn}/*"
        Condition = {
          StringNotEquals = { "s3:x-amz-server-side-encryption" = "aws:kms" }
        }
      }
    ]
  })
  depends_on = [aws_s3_bucket_public_access_block.data_lake]
}

module "redshift" {
  source                 = "./redshift"
  enabled                = var.enable_redshift
  name_prefix            = local.name_prefix
  kms_key_arn            = aws_kms_key.data.arn
  data_lake_bucket_arn   = aws_s3_bucket.data_lake.arn
}
