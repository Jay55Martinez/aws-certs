import boto3
from botocore.exceptions import ClientError

dynamodb = boto3.resource("dynamodb", region_name="us-east-1")

table = dynamodb.Table("InventoryLab")

try:
    response = table.delete_item(
        Key={
            "ProductID": "P001"
        },
        ConditionExpression="#stock = :zero",
        ExpressionAttributeNames={
            "#stock": "Stock"
        },
        ExpressionAttributeValues={
            ":zero": 0
        }
    )
    print("Product Removed")
    
except ClientError as e:
    if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
        print("Stock is still remaining")
    else:
        raise