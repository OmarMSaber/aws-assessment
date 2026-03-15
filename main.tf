data "archive_file" "greeter" {
  type        = "zip"
  source_dir  = "${path.module}/lambdas/greeter"
  output_path = "${path.module}/.build/greeter.zip"
}

data "archive_file" "dispatcher" {
  type        = "zip"
  source_dir  = "${path.module}/lambdas/dispatcher"
  output_path = "${path.module}/.build/dispatcher.zip"
}

module "region_us_east_1" {
  source = "./modules/regional-stack"

  providers = {
    aws = aws.us_east_1
  }

  region                = "us-east-1"
  cognito_user_pool_id  = aws_cognito_user_pool.main.id
  cognito_user_pool_arn = aws_cognito_user_pool.main.arn
  cognito_client_id     = aws_cognito_user_pool_client.client.id
  email                 = var.email
  github_repo           = var.github_repo
  sns_topic_arn         = var.sns_topic_arn

  greeter_zip_path    = data.archive_file.greeter.output_path
  greeter_zip_hash    = data.archive_file.greeter.output_base64sha256
  dispatcher_zip_path = data.archive_file.dispatcher.output_path
  dispatcher_zip_hash = data.archive_file.dispatcher.output_base64sha256

  vpc_cidr = "10.0.0.0/16"
}

module "region_eu_west_1" {
  source = "./modules/regional-stack"

  providers = {
    aws = aws.eu_west_1
  }

  region                = "eu-west-1"
  cognito_user_pool_id  = aws_cognito_user_pool.main.id
  cognito_user_pool_arn = aws_cognito_user_pool.main.arn
  cognito_client_id     = aws_cognito_user_pool_client.client.id
  email                 = var.email
  github_repo           = var.github_repo
  sns_topic_arn         = var.sns_topic_arn

  greeter_zip_path    = data.archive_file.greeter.output_path
  greeter_zip_hash    = data.archive_file.greeter.output_base64sha256
  dispatcher_zip_path = data.archive_file.dispatcher.output_path
  dispatcher_zip_hash = data.archive_file.dispatcher.output_base64sha256

  vpc_cidr = "10.1.0.0/16"
}
