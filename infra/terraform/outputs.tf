output "cloudfront_url" {
  description = "Live frontend URL."
  value       = "https://${aws_cloudfront_distribution.frontend.domain_name}"
}

output "api_gateway_url" {
  description = "Direct API Gateway URL."
  value       = aws_apigatewayv2_stage.default.invoke_url
}

output "frontend_bucket" {
  value = aws_s3_bucket.frontend.id
}

output "events_bucket" {
  value = aws_s3_bucket.events.id
}

output "cloudfront_distribution_id" {
  value = aws_cloudfront_distribution.frontend.id
}

output "recommendation_approval_state_machine_arn" {
  value = aws_sfn_state_machine.recommendation_approval.arn
}

output "glue_job_name" {
  value = aws_glue_job.delivery_flow.name
}

output "athena_workgroup" {
  value = aws_athena_workgroup.readonly.name
}
