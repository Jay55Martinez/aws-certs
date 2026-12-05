import truststore

truststore.inject_into_ssl()

import os
import boto3
import pytest
from requests_aws4auth import AWS4Auth


@pytest.fixture
def api_url():
    return os.environ["API_URL"]


@pytest.fixture
def bucket():
    return os.environ["TEST_BUCKET"]


@pytest.fixture
def aws_auth():
    session = boto3.Session()
    credentials = session.get_credentials()

    if credentials is None:
        pytest.fail("No AWS credentials found")

    # Temporary debugging statements
    print("Credential provider:", credentials.method)
    print("AWS identity:", session.client("sts").get_caller_identity()["Arn"])

    return AWS4Auth(
        region="us-east-1",
        service="execute-api",
        refreshable_credentials=credentials
    )