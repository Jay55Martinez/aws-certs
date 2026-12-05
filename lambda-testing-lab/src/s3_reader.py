import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

import boto3
from botocore.exceptions import ClientError
import json

s3 = boto3.client("s3")

def lambda_handler(event, context):
    logger.info("Lambda invoked!")

    body = event.get("body")
    body = json.loads(body) if body else {}

    bucket = body.get("bucket")
    key = body.get("key")

    if not bucket or not key:
        logger.error("Bucket or key not provided")
        return {
            "statusCode": 400,
            "body": "Bucket and key are required"
        }

    try:
        response = s3.get_object(
            Bucket=bucket,
            Key=key
        )
    except ClientError as error:
        if error.response["Error"]["Code"] == "NoSuchKey":
            logger.error("Object not found")
            return {
                "statusCode": 404,
                "body": "Object not found"
            }
        elif error.response["Error"]["Code"] == "AccessDenied":
            logger.error("Access denied")
            return {
                "statusCode": 403,
                "body": "Access denied"
            }
        raise

    content = response["Body"].read().decode("utf-8")

    logger.info("Object retrieved successfully")

    return {
        "statusCode": 200,
        "body": content
    }
