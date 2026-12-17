# AWS Cloud Data Engineering & CI/CD Platform

An enterprise-style, testable AWS medallion data platform for a fictional multinational e-commerce company.
It implements working local Python ingestion and quality code plus deployment-ready AWS Glue, Lambda, Step Functions,
S3, Athena, DynamoDB, EventBridge, CloudWatch, and Terraform resources.

> AWS resources are not deployed by repository tests. Deployment is paid/credential-dependent and requires AWS authorization.

## Business problem

The platform ingests customers, orders, products, payments, and inventory from CSV, JSON, and REST sources,
preserves historical Bronze records, publishes deduplicated validated Silver Parquet data, and creates analytics-ready
Gold datasets for sales, customer, product, inventory, and payment reporting.

## Architecture

```mermaid
flowchart LR
  Source[CSV / JSON / REST] --> Ingest[Lambda Ingestion]
  Ingest --> Bronze[(S3 Bronze)]
  Bronze --> Quality[Lambda / PySpark Validation]
  Quality --> Silver[(S3 Silver Parquet)]
  Silver --> GlueGold[Glue Gold Analytics]
  GlueGold --> Gold[(S3 Gold Parquet)]
  Gold --> Athena[Athena]
  Bronze --> Catalog[Glue Data Catalog]
  Silver --> Catalog
  Gold --> Catalog
  EventBridge --> SFN[Step Functions]
  SFN --> GlueJobs[Glue Jobs]
  SFN --> Status[Lambda Status]
  GlueJobs --> Gold
  SFN --> SNS[SNS Alerts]
```

## Medallion data lake

```text
s3://<data-lake>/bronze/<source>/year=YYYY/month=MM/day=DD/batch=<batch-id>/<file>
s3://<data-lake>/silver/<source>/year=YYYY/month=MM/day=DD/<partitions>/...
s3://<data-lake>/gold/sales/year=YYYY/month=MM/<partition>/...
s3://<data-lake>/quarantine/<source>/<reason>/...
```

## Technology

- Python 3.11, PySpark, boto3
- AWS S3, KMS, Glue, Athena, Lambda, Step Functions, EventBridge, DynamoDB, CloudWatch, SNS
- Terraform 1.6+, AWS provider 5.x
- GitHub Actions with AWS OIDC
- Pytest, Ruff, Moto
- Optional Redshift Serverless

## Repository layout

| Path | Purpose |
|---|---|
| `src/` | Reusable ingestion, transformation, validation, storage, and key utilities |
| `aws/lambda/` | Ingestion, quality, status, and notification Lambda handlers |
| `glue/` | Customer, order, product, payment, and Gold Glue PySpark jobs |
| `step_functions/` | Amazon States Language pipeline definition |
| `athena/` | Analytical and catalog SQL |
| `terraform/` | AWS infrastructure and optional Redshift module |
| `environments/` | Dev, staging, and production tfvars examples |
| `tests/` | Unit, AWS-independent, Terraform, CI/CD, and workflow tests |
| `data/sample/` | Deterministic sample input and expected output |

## Local setup

```bash
python -m venv .venv
.venv/Scripts/activate
python -m pip install -r requirements.txt
python -m pytest tests -q
python -m ruff check src aws glue tests
python -m compileall -q src aws glue
python scripts/package_lambdas.py
```

Terraform formatting and validation:

```bash
cd terraform
terraform fmt -check -recursive
terraform init -backend=false
terraform validate
```

## AWS deployment

1. Create an S3 bucket and DynamoDB table for remote Terraform state outside the application stack.
2. Configure GitHub OIDC in AWS and create a deployment role trust policy for this repository.
3. Store the role ARN in the GitHub environment variable `AWS_DEPLOY_ROLE_ARN`.
4. Build Lambda packages with `python scripts/package_lambdas.py`.
5. Upload Glue scripts to `s3://<bucket>/scripts/glue/<job>/<job>_etl.py`.
6. Configure backend settings, copy an environment tfvars example, and run the deployment workflow.
7. Run `terraform plan` and inspect it before applying production changes.

No AWS credentials are required for normal repository tests. OIDC is used only by the deployment workflow.

## Security

- S3 blocks public access and enforces TLS/KMS encryption.
- IAM roles are scoped to specific data, logging, DynamoDB, SNS, Glue, Lambda, and state execution actions.
- Terraform state should use S3 with versioning, encryption, TLS, and DynamoDB locking.
- No access keys, passwords, account IDs, or secret values are stored in code.
- KMS key rotation and CloudWatch log retention are enabled.

## Incremental processing

Watermarks are stored in DynamoDB by source. Extraction selects records whose `updated_at` exceeds the current
watermark, and the watermark is advanced only after a successful downstream stage. Batch and partition identifiers
ensure reprocessed files remain traceable.

## Data quality

The quality framework validates required fields, duplicate identifiers, email formats, and record-level business
constraints. Invalid records are carried to quarantine locations. Gold publication is downstream of Silver quality
success and payment reconciliation.

## Monitoring and cost

CloudWatch tracks Lambda logs and pipeline alarms; SNS receives failure alerts; log groups retain 14 days.
Athena uses partition pruning and Parquet; Glue uses G.1X workers. Redshift Serverless is disabled by default.
Lifecycle rules transition Bronze data to Infrequent Access and Glacier and expire old versions.

AWS services may incur charges. Athena, Glue, Redshift Serverless, Lambda, logs, SNS, S3, and KMS are not free.
