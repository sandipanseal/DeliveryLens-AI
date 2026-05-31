# DeliveryLens AI architecture

## Purpose

DeliveryLens AI explains where software-delivery work is slowing down between Jira
tickets, GitLab merge requests and CI pipelines. It pairs each recommendation with
evidence and measures the result of an intervention.

## Local runtime

```mermaid
flowchart LR
    Browser --> FastAPI
    FastAPI --> Static[Static dashboard]
    FastAPI --> Store[Bootstrap JSON event store]
    Store --> Metrics[Flow metric engine]
    Store --> Diagnosis[Deterministic diagnosis baseline]
    Store --> Text2SQL[Allowlisted Text2SQL templates]
```

The local runtime is deliberately reproducible. It needs no external services and makes
no network requests until live integration credentials are configured.

## AWS serverless deployment

```mermaid
flowchart LR
    User --> CF[CloudFront]
    CF --> S3FE[Private S3 frontend]
    CF --> APIGW[API Gateway HTTP API]
    APIGW --> API[API Lambda]

    Jira[Jira webhook] --> APIGW
    GitLab[GitLab webhook] --> APIGW
    API --> SQS[SQS ingestion queue]
    SQS --> Worker[Worker Lambda]
    SQS -. 3 failed attempts .-> DLQ[SQS DLQ]
    Worker --> Raw[S3 raw event lake]
    Worker --> DDB[DynamoDB raw-event index]

    Scheduler[EventBridge Scheduler] --> Glue[AWS Glue PySpark ETL]
    Raw --> Glue
    Glue --> Gold[S3 curated Parquet metrics]
    Gold --> Athena[Athena read-only views]
    APIGW --> Text2SQL[Guarded query API]
    Text2SQL --> Athena

    Recommendation --> SFN[Step Functions Standard workflow]
    SFN --> Approval[SQS approval queue]
    Maintainer --> Callback[SendTaskSuccess / SendTaskFailure]
    Callback --> SFN
```

## Production boundaries

- The checked-in API verifies webhook secrets and queues accepted events.
- The worker stores immutable raw webhook payloads in S3 and indexes them in DynamoDB.
- The Glue job transforms normalized events into curated ticket-level metrics.
- The local Text2SQL implementation returns allowlisted SQL templates and executes
  equivalent Python aggregations against bootstrap data.
- A production Athena executor should use only the curated view, the provisioned
  workgroup and a read-only IAM role.
- The Step Functions state machine pauses on a callback token. A production approval
  UI must store that token securely and call `SendTaskSuccess` or `SendTaskFailure`.
- The DSPy optimizer runs offline against labelled evaluation cases. The production API retains a
  deterministic fallback.

## Security decisions

- S3 frontend access is private through a CloudFront origin access control.
- The S3 event bucket uses server-side encryption and versioning.
- Jira webhook payloads require an HMAC signature from a relay under your control.
- GitLab webhook payloads require the configured GitLab secret token.
- Integration credentials belong in a secret manager for a live deployment.
- Athena queries must run through a workgroup with an enforced scan limit.
- Recommendation writes require explicit human approval.
