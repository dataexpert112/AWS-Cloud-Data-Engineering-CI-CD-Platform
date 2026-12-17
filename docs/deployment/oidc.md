# GitHub OIDC deployment

Create an IAM OIDC provider for `https://token.actions.githubusercontent.com`, then create a deployment role trust
policy restricted to the repository and environment subject. Example subject:

```text
repo:dataexpert112/Enterprise-data-lakehouse-platform:environment:production
```

Set `AWS_DEPLOY_ROLE_ARN` as a GitHub environment variable in Development, Staging, and Production. The deployment
workflow uses `aws-actions/configure-aws-credentials` and never stores access keys.

Grant the role only the Terraform APIs needed for the data lake, IAM, Glue, Lambda, Step Functions, Athena,
EventBridge, CloudWatch, SNS, DynamoDB, KMS, and optional Redshift resources.
