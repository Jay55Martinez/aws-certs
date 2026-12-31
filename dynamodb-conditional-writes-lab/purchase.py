import boto3
from botocore.exceptions import ClientError

dynamodb = boto3.resource(
    "dynamodb",
    region_name="us-east-1"
)

table = dynamodb.Table("InventoryLab")

quantity = 5

try:
    response = table.update_item(
        Key={
            "ProductID": "P001"
        },
        UpdateExpression="SET #stock = #stock - :quantity",
        ConditionExpression="#stock >= :quantity",
        ExpressionAttributeNames={
            "#stock": "Stock"
        },
        ExpressionAttributeValues={
            ":quantity": quantity
        },
        ReturnValues="UPDATED_NEW"
    )

    print("Purchase successful")
    print(response["Attributes"])

except ClientError as e:
    if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
        print("Insufficient inventory")
    else:
        raise