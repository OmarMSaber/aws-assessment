resource "aws_cloudwatch_log_group" "greeter" {
  name              = "/aws/lambda/unleash-greeter-${var.region}"
  retention_in_days = 7

  tags = {
    Name = "greeter-logs-${var.region}"
  }
}

resource "aws_cloudwatch_log_group" "dispatcher" {
  name              = "/aws/lambda/unleash-dispatcher-${var.region}"
  retention_in_days = 7

  tags = {
    Name = "dispatcher-logs-${var.region}"
  }
}

resource "aws_cloudwatch_log_group" "ecs" {
  name              = "/ecs/unleash-sns-publisher-${var.region}"
  retention_in_days = 7

  tags = {
    Name = "ecs-logs-${var.region}"
  }
}

resource "aws_cloudwatch_log_group" "api_gw" {
  name              = "/aws/apigateway/unleash-api-${var.region}"
  retention_in_days = 7

  tags = {
    Name = "apigw-logs-${var.region}"
  }
}
