variable "region" {
  description = "AWS region for this stack deployment"
  type        = string
}

variable "cognito_user_pool_id" {
  description = "Cognito User Pool ID (from us-east-1)"
  type        = string
}

variable "cognito_user_pool_arn" {
  description = "Cognito User Pool ARN (from us-east-1)"
  type        = string
}

variable "cognito_client_id" {
  description = "Cognito User Pool Client ID"
  type        = string
}

variable "email" {
  description = "Email address for SNS verification payloads"
  type        = string
}

variable "github_repo" {
  description = "GitHub repository URL for SNS verification payloads"
  type        = string
}

variable "sns_topic_arn" {
  description = "Unleash Live SNS Topic ARN for verification"
  type        = string
}

variable "greeter_zip_path" {
  description = "Path to the greeter Lambda deployment package"
  type        = string
}

variable "greeter_zip_hash" {
  description = "Base64-encoded SHA256 hash of the greeter Lambda package"
  type        = string
}

variable "dispatcher_zip_path" {
  description = "Path to the dispatcher Lambda deployment package"
  type        = string
}

variable "dispatcher_zip_hash" {
  description = "Base64-encoded SHA256 hash of the dispatcher Lambda package"
  type        = string
}

variable "vpc_cidr" {
  description = "CIDR block for the regional VPC"
  type        = string
}
