
import boto3
from botocore.exceptions import ClientError


def lambda_handler(event, context):
    bucket = event.get("bucket")
    key = event.get("key")

    if not bucket or not key:
        return {
            "statusCode": 400,
            "body": "Bucket and key are required"
        }

    s3 = boto3.client("s3")

    try:
        response = s3.get_object(
            Bucket=bucket,
            Key=key
        )
    except ClientError as error:
        if error.response["Error"]["Code"] == "NoSuchKey":
            return {
                "statusCode": 404,
                "body": "Object not found"
            }
        elif error.response["Error"]["Code"] == "AccessDenied":
            return {
                "statusCode": 403,
                "body": "Access denied"
            }
        raise

    content = response["Body"].read().decode("utf-8")

    return {
        "statusCode": 200,
        "body": content
    }
