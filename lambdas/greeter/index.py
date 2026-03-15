"""Greeter Lambda — GET /greet"""

import json
import logging
import os
import time
import uuid

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event, context):
    region = os.environ.get("DEPLOY_REGION", os.environ.get("AWS_REGION"))
    email = os.environ["EMAIL"]
    repo = os.environ["GITHUB_REPO"]
    table_name = os.environ["TABLE_NAME"]
    sns_topic_arn = os.environ["SNS_TOPIC_ARN"]

    try:
        dynamodb = boto3.resource("dynamodb")
        table = dynamodb.Table(table_name)
        table.put_item(
            Item={
                "id": str(uuid.uuid4()),
                "region": region,
                "timestamp": str(int(time.time())),
                "request_id": context.aws_request_id,
                "email": email,
            }
        )
        logger.info("DynamoDB write succeeded in %s", region)

        sns = boto3.client("sns", region_name="us-east-1")
        payload = {
            "email": email,
            "source": "Lambda",
            "region": region,
            "repo": repo,
        }
        sns.publish(
            TopicArn=sns_topic_arn,
            Message=json.dumps(payload),
            Subject="Candidate Verification - Lambda",
        )
        logger.info("SNS publish succeeded to %s", sns_topic_arn)

    except ClientError as exc:
        logger.error("AWS API error: %s", exc)
        return {
            "statusCode": 502,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps(
                {
                    "error": "Upstream AWS service error",
                    "detail": str(exc),
                    "region": region,
                }
            ),
        }

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(
            {
                "message": "Greeting logged successfully",
                "region": region,
                "request_id": context.aws_request_id,
            }
        ),
    }
