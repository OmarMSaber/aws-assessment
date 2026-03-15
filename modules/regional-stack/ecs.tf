resource "aws_ecs_cluster" "main" {
  name = "unleash-cluster-${var.region}"

  setting {
    name  = "containerInsights"
    value = "disabled"
  }

  tags = {
    Name = "unleash-cluster-${var.region}"
  }
}

resource "aws_ecs_task_definition" "sns_publisher" {
  family                   = "unleash-sns-publisher-${var.region}"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = "256"
  memory                   = "512"
  execution_role_arn       = aws_iam_role.ecs_execution.arn
  task_role_arn            = aws_iam_role.ecs_task.arn

  container_definitions = jsonencode([
    {
      name      = "sns-publisher"
      image     = "amazon/aws-cli:2.22.35"
      essential = true

      command = [
        "sns", "publish",
        "--topic-arn", var.sns_topic_arn,
        "--region", "us-east-1",
        "--message", jsonencode({
          email  = var.email
          source = "ECS"
          region = var.region
          repo   = var.github_repo
        })
      ]

      logConfiguration = {
        logDriver = "awslogs"
        options = {
          "awslogs-group"         = aws_cloudwatch_log_group.ecs.name
          "awslogs-region"        = var.region
          "awslogs-stream-prefix" = "ecs"
        }
      }
    }
  ])

  tags = {
    Name = "unleash-sns-publisher-${var.region}"
  }
}
