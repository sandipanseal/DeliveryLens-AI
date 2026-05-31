$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$terraformDir = Join-Path $root "infra\terraform"
$frontendDir = Join-Path $root "frontend"

$bucket = terraform -chdir=$terraformDir output -raw frontend_bucket
$distribution = terraform -chdir=$terraformDir output -raw cloudfront_distribution_id

aws s3 sync $frontendDir "s3://$bucket" --delete
aws cloudfront create-invalidation --distribution-id $distribution --paths "/*"

