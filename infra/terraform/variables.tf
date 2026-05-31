variable "aws_region" {
  description = "AWS region for the serverless deployment."
  type        = string
  default     = "eu-central-1"
}

variable "project_name" {
  description = "Prefix for AWS resource names."
  type        = string
  default     = "deliverylens-ai"
}

variable "lambda_zip_path" {
  description = "Path to the Lambda ZIP created by scripts/build_lambda.ps1."
  type        = string
  default     = "../../dist/lambda-package.zip"
}

variable "jira_webhook_secret" {
  description = "HMAC secret expected from the Jira webhook relay."
  type        = string
  sensitive   = true
}

variable "gitlab_webhook_secret" {
  description = "Secret token configured on the GitLab project webhook."
  type        = string
  sensitive   = true
}

variable "enable_daily_glue_schedule" {
  description = "Enable the daily Glue ETL schedule after uploading normalized events."
  type        = bool
  default     = false
}
