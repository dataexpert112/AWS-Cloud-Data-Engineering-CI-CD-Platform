# Architecture diagrams

## 1. Complete AWS architecture

```mermaid
flowchart LR
  CSVJSON[CSV / JSON / REST] --> S3[Encrypted S3 Data Lake]
  S3 --> EB[EventBridge / S3 Notification]
  EB --> L1[Ingestion Lambda]
  L1 --> SFN[Step Functions]
  SFN --> G1[Glue Customer / Order / Product / Payment Jobs]
  G1 --> C[Glue Data Catalog]
  G1 --> A[Athena]
  G1 --> G[Gold Parquet]
  G --> L2[Status and Notification Lambdas]
  L2 --> CW[CloudWatch / SNS]
```

## 2. S3 Medallion data lake

```mermaid
flowchart TD
  I[Source Batch] --> B[Bronze: original records]
  B --> S[Silver: standardized, deduplicated, Parquet]
  S --> Q[Quarantine: rejected records]
  S --> GD[Gold: sales, customers, products]
  GD --> ATH[Athena]
```

## 3. Glue ETL workflow

```mermaid
flowchart LR
  Bronze --> Customer[Customer ETL]
  Bronze --> Order[Order ETL]
  Bronze --> Product[Product ETL]
  Bronze --> Payment[Payment ETL]
  Customer --> Silver
  Order --> Silver
  Product --> Silver
  Payment --> Silver
  Silver --> Gold[Gold Analytics ETL]
```

## 4. Lambda event processing

```mermaid
sequenceDiagram
  participant S3
  participant Ingest
  participant SFN
  participant Quality
  S3->>Ingest: ObjectCreated
  Ingest->>Ingest: Validate source and extension
  Ingest->>SFN: Return batch metadata
  SFN->>Quality: Validate records
  Quality-->>SFN: Pass or failure
```

## 5. Step Functions orchestration

```mermaid
stateDiagram-v2
  [*] --> ValidateSource
  ValidateSource --> ProcessDomains
  ProcessDomains --> GoldAnalytics
  GoldAnalytics --> StatusTracker
  StatusTracker --> [*]
  ValidateSource --> FailureNotification: Catch
  ProcessDomains --> FailureNotification: Catch
  GoldAnalytics --> FailureNotification: Catch
  FailureNotification --> PipelineFailed
```

## 6. Terraform infrastructure

```mermaid
flowchart TD
  TF[Terraform Root] --> S3[S3 / KMS]
  TF --> IAM[IAM Roles]
  TF --> Glue[Glue Jobs / Crawlers / Catalog]
  TF --> Lambda[Lambda Functions]
  TF --> SFN[Step Functions]
  TF --> Monitor[CloudWatch / SNS / EventBridge]
  TF --> Athena[Athena Workgroup]
  TF --> Optional[Optional Redshift Module]
```

## 7. GitHub Actions CI/CD

```mermaid
flowchart LR
  PR[Pull Request] --> PRV[Lint / Test / Terraform Validate]
  Main[Push to Main] --> CI[Test / Package / Validate]
  Tag[Release Tag] --> Release[Artifact / GitHub Release]
  Manual[Environment Dispatch] --> OIDC[GitHub OIDC]
  OIDC --> Plan[Terraform Plan]
  Plan --> Approval[Environment Approval]
  Approval --> Apply[Terraform Apply]
```

## 8. AWS deployment workflow

```mermaid
sequenceDiagram
  participant GH as GitHub Actions
  participant IAM as AWS OIDC Role
  participant TF as Terraform
  participant AWS as AWS Services
  GH->>IAM: Request web identity
  IAM-->>GH: Temporary credentials
  GH->>TF: Package and plan
  TF->>AWS: Deploy approved infrastructure
  AWS-->>GH: Outputs and verification
```
