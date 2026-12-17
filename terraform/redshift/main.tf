variable "enabled" { type = bool }
variable "name_prefix" { type = string }
variable "kms_key_arn" { type = string }
variable "data_lake_bucket_arn" { type = string }

resource "aws_redshiftserverless_namespace" "analytics" {
  count             = var.enabled ? 1 : 0
  namespace_name    = "${var.name_prefix}-warehouse"
  db_name           = "enterprise"
  kms_key_id        = var.kms_key_arn
  iam_roles         = [aws_iam_role.redshift[0].arn]
  admin_username    = "dbadmin"
  manage_admin_password = true
}

resource "aws_redshiftserverless_workgroup" "analytics" {
  count        = var.enabled ? 1 : 0
  namespace_name = aws_redshiftserverless_namespace.analytics[0].namespace_name
  workgroup_name = "${var.name_prefix}-workgroup"
  publicly_accessible = false
}

resource "aws_iam_role" "redshift" {
  count = var.enabled ? 1 : 0
  name  = "${var.name_prefix}-redshift-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = { Service = "redshift.amazonaws.com" }
      Action = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "redshift" {
  count = var.enabled ? 1 : 0
  name  = "redshift-s3-read"
  role  = aws_iam_role.redshift[0].id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = ["s3:GetObject", "s3:ListBucket"], Resource = [var.data_lake_bucket_arn, "${var.data_lake_bucket_arn}/*"] }]
  })
}
