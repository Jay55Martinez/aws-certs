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

    credentials = session.get_credentials().get_frozen_credentials()

    return AWS4Auth(
        credentials.access_key,
        credentials.secret_key,
        "us-east-1",
        "execute-api",
        session_token=credentials.token
    )