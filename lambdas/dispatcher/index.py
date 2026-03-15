"""Dispatcher Lambda — POST /dispatch"""

import json
import logging
import os

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event, context):
    ecs_cluster = os.environ["ECS_CLUSTER"]
    task_definition = os.environ["TASK_DEFINITION"]
    subnets = json.loads(os.environ["SUBNETS"])
    security_groups = json.loads(os.environ["SECURITY_GROUPS"])
    region = os.environ.get("DEPLOY_REGION", os.environ.get("AWS_REGION"))

    try:
        ecs = boto3.client("ecs")

        response = ecs.run_task(
            cluster=ecs_cluster,
            taskDefinition=task_definition,
            launchType="FARGATE",
            count=1,
            networkConfiguration={
                "awsvpcConfiguration": {
                    "subnets": subnets,
                    "assignPublicIp": "ENABLED",
                    "securityGroups": security_groups,
                }
            },
        )
    except ClientError as exc:
        logger.error("ECS RunTask API error: %s", exc)
        return {
            "statusCode": 502,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps(
                {
                    "error": "ECS RunTask API error",
                    "detail": str(exc),
                    "region": region,
                }
            ),
        }

    # Check for partial failures (API succeeded but task placement failed)
    if response.get("failures"):
        reasons = [f["reason"] for f in response["failures"]]
        logger.error("ECS task placement failures: %s", reasons)
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps(
                {
                    "error": "Failed to run ECS task",
                    "failures": reasons,
                    "region": region,
                }
            ),
        }

    task_arn = response["tasks"][0]["taskArn"]
    logger.info("ECS task dispatched: %s", task_arn)

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(
            {
                "message": "ECS task dispatched successfully",
                "region": region,
                "taskArn": task_arn,
            }
        ),
    }
