resource "aws_lambda_function" "greeter" {
  function_name    = "unleash-greeter-${var.region}"
  role             = aws_iam_role.greeter_lambda.arn
  handler          = "index.handler"
  runtime          = "python3.12"
  filename         = var.greeter_zip_path
  source_code_hash = var.greeter_zip_hash
  timeout          = 30
  memory_size      = 128

  environment {
    variables = {
      TABLE_NAME    = aws_dynamodb_table.greeting_logs.name
      SNS_TOPIC_ARN = var.sns_topic_arn
      EMAIL         = var.email
      GITHUB_REPO   = var.github_repo
      DEPLOY_REGION = var.region
    }
  }

  depends_on = [
    aws_iam_role_policy.greeter_lambda,
    aws_cloudwatch_log_group.greeter,
  ]
}

resource "aws_lambda_function" "dispatcher" {
  function_name    = "unleash-dispatcher-${var.region}"
  role             = aws_iam_role.dispatcher_lambda.arn
  handler          = "index.handler"
  runtime          = "python3.12"
  filename         = var.dispatcher_zip_path
  source_code_hash = var.dispatcher_zip_hash
  timeout          = 30
  memory_size      = 128

  environment {
    variables = {
      ECS_CLUSTER     = aws_ecs_cluster.main.name
      TASK_DEFINITION = aws_ecs_task_definition.sns_publisher.arn
      SUBNETS         = jsonencode(aws_subnet.public[*].id)
      SECURITY_GROUPS = jsonencode([aws_security_group.ecs_task.id])
      DEPLOY_REGION   = var.region
    }
  }

  depends_on = [
    aws_iam_role_policy.dispatcher_lambda,
    aws_cloudwatch_log_group.dispatcher,
  ]
}
