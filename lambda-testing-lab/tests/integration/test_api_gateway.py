import requests


def test_read_s3_file_success(api_url, bucket, aws_auth):

    response = requests.post(
        api_url,
        json={
            "bucket": bucket,
            "key": "hello.txt"
        },
        auth=aws_auth,
        timeout=15
    )

    assert response.status_code == 200, response.text
    assert response.text == "Hello World!"