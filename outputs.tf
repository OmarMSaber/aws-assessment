output "cognito_user_pool_id" {
  description = "Cognito User Pool ID (us-east-1)"
  value       = aws_cognito_user_pool.main.id
}

output "cognito_client_id" {
  description = "Cognito User Pool Client ID"
  value       = aws_cognito_user_pool_client.client.id
}

output "us_east_1_api_url" {
  description = "API Gateway invoke URL for us-east-1"
  value       = module.region_us_east_1.api_url
}

output "eu_west_1_api_url" {
  description = "API Gateway invoke URL for eu-west-1"
  value       = module.region_eu_west_1.api_url
}

output "test_command" {
  description = "Command to run the test script with all required environment variables"
  value       = <<-EOT
    export COGNITO_POOL_ID="${aws_cognito_user_pool.main.id}"
    export COGNITO_CLIENT_ID="${aws_cognito_user_pool_client.client.id}"
    export TEST_USERNAME="${var.email}"
    export TEST_PASSWORD="<your_password>"
    export API_URL_US_EAST_1="${module.region_us_east_1.api_url}"
    export API_URL_EU_WEST_1="${module.region_eu_west_1.api_url}"
    python3 scripts/test.py
  EOT
}
