# AWS deployment guide

## Prerequisites

- AWS CLI authenticated to a sandbox account
- Terraform `>= 1.7`
- Python `3.12`
- PowerShell `7+`
- A low monthly AWS Budget alert configured before deployment

## 1. Build the Lambda package

From the repository root:

```powershell
.\scripts\build_lambda.ps1
```

This creates `dist/lambda-package.zip`.

## 2. Apply Terraform

```powershell
Set-Location infra\terraform
$env:TF_VAR_jira_webhook_secret = "replace-me"
$env:TF_VAR_gitlab_webhook_secret = "replace-me"
terraform init
terraform plan
terraform apply
Set-Location ..\..
```

The daily Glue schedule is disabled by default to avoid surprise cost. Enable it after
normalized events are present:

```powershell
terraform -chdir=infra\terraform apply -var="enable_daily_glue_schedule=true"
```

## 3. Upload the frontend

```powershell
.\scripts\deploy_frontend.ps1
terraform -chdir=infra\terraform output -raw cloudfront_url
```

## 4. Configure secrets

Terraform accepts webhook secrets to keep the initial stack compact. For an operational deployment,
move integration and webhook secrets to AWS Secrets Manager and load them at runtime.

## 5. Create the Athena view

After normalized events have been written and a Glue crawler or explicit catalog table
has exposed the curated Parquet output, run:

```text
analytics/athena/create_views.sql
```

Use only the provisioned read-only workgroup for Text2SQL execution.

## 6. Tear down the stack

```powershell
terraform -chdir=infra\terraform destroy
```

Inspect retained S3 data before deleting any bucket contents manually.
