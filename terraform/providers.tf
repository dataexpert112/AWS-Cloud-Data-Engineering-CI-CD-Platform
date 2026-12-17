provider "aws" {
  region = var.aws_region
  default_tags {
    tags = {
      Project     = "EnterpriseDataLakehouse"
      Environment = var.environment
      ManagedBy   = "Terraform"
    }
  }
}
