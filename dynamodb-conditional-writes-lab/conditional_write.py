import boto3
from botocore.exceptions import ClientError

dynamodb = boto3.resource(
    "dynamodb",
    region_name="us-east-1"
)

table = dynamodb.Table("InventoryLab")

try:
    table.put_item(
        Item={
            "ProductID": "P001",
            "ProductName": "Monitor",
            "Stock": 5
        },
        ConditionExpression="attribute_not_exists(ProductID)"
    )

    print("Product created successfully")

except ClientError as e:
    if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
        print("Product already exists")
    else:
        raise