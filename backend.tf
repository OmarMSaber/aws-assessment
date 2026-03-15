# Remote state (uncomment for team/production use):
# terraform {
#   backend "s3" {
#     bucket         = "your-terraform-state-bucket"
#     key            = "unleash-assessment/terraform.tfstate"
#     region         = "us-east-1"
#     dynamodb_table = "terraform-state-lock"
#     encrypt        = true
#   }
# }
