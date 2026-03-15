variable "email" {
  description = "Your email address for Cognito test user and SNS verification payloads"
  type        = string
}

variable "github_repo" {
  description = "Your GitHub repository URL (e.g., https://github.com/user/aws-assessment)"
  type        = string
}

variable "test_user_password" {
  description = "Password for the Cognito test user (min 8 chars, upper+lower+number)"
  type        = string
  sensitive   = true
}

variable "sns_topic_arn" {
  description = "Unleash Live candidate verification SNS Topic ARN"
  type        = string
  default     = "arn:aws:sns:us-east-1:637226132752:Candidate-Verification-Topic"
}
