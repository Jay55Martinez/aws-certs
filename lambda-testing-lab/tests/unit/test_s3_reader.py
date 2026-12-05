
from io import BytesIO
from unittest.mock import MagicMock

import pytest
from botocore.exceptions import ClientError

import src.s3_reader as s3_reader


@pytest.fixture
def mock_s3(monkeypatch):
    fake_client = MagicMock()

    monkeypatch.setattr(s3_reader, "s3", fake_client)

    return fake_client


def test_read_s3_file_success(mock_s3):
    mock_s3.get_object.return_value = {
        "Body": BytesIO(b"Hello from S3!")
    }

    event = {
  "version": "2.0",
  "body": "{\"bucket\":\"my-study-bucket\",\"key\":\"hello.txt\"}"
}

    result = s3_reader.lambda_handler(event, None)

    assert result["statusCode"] == 200
    assert result["body"] == "Hello from S3!"

    mock_s3.get_object.assert_called_once_with(
        Bucket="my-study-bucket",
        Key="hello.txt"
    )


def test_missing_input(mock_s3):
    event = {
  "version": "2.0",
  "body": "{\"bucket\":\"my-study-bucket\"}"
}

    result = s3_reader.lambda_handler(event, None)

    assert result["statusCode"] == 400
    mock_s3.get_object.assert_not_called()


def test_s3_file_not_found(mock_s3):
    mock_s3.get_object.side_effect = ClientError(
        {
            "Error": {
                "Code": "NoSuchKey",
                "Message": "The key does not exist"
            }
        },
        "GetObject"
    )

    event = {
        "version": "2.0",
        "body": "{\"bucket\":\"my-study-bucket\",\"key\":\"missing.txt\"}"
    }

    result = s3_reader.lambda_handler(event, None)

    assert result["statusCode"] == 404
    assert result["body"] == "Object not found"
    
def test_s3_permission_error(mock_s3):
    mock_s3.get_object.side_effect = ClientError(
        {
            "Error": {
                "Code": "AccessDenied",
                "Message": "Access Denied"
            }
        },
        "GetObject"
    )

    event = {
        "version": "2.0",
        "body": "{\"bucket\":\"my-study-bucket\",\"key\":\"restricted.txt\"}"
    }

    result = s3_reader.lambda_handler(event, None)

    assert result["statusCode"] == 403
    assert result["body"] == "Access denied"