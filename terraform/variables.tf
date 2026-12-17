variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "environment" {
  type = string
  validation {
    condition     = contains(["dev", "staging", "production"], var.environment)
    error_message = "environment must be dev, staging, or production."
  }
}

variable "project_name" {
  type    = string
  default = "enterprise-data-lakehouse"
}

variable "enable_redshift" {
  type    = bool
  default = false
}

variable "alert_email" {
  type    = string
  default = ""
  description = "Optional SNS subscription email; leave empty to avoid creating a subscription."
}

variable "github_repository" {
  type        = string
  default     = "dataexpert112/Enterprise-data-lakehouse-platform"
  description = "Owner/repository allowed to assume the deployment role."
}
