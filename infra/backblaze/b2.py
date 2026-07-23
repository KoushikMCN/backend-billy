import boto3
import os
from dotenv import load_dotenv
import uuid
load_dotenv()

class B2Service:

    def __init__(self):
        self.client = boto3.client(
            service_name="s3",
            endpoint_url=os.getenv("B2_ENDPOINT_URL"),
            aws_access_key_id=os.getenv("B2_ACCESS_KEY_ID"),
            aws_secret_access_key=os.getenv("B2_SECRET_ACCESS_KEY"),
            region_name="eu-central-003",
        )

    def upload_file(self, file, bucket_name):
        try:
            extension = file.filename.split(".")[-1]
            key = f"bills/{uuid.uuid4()}.{extension}"

            self.client.upload_fileobj(
                Fileobj=file.file,
                Bucket=bucket_name,
                Key=key,
                ExtraArgs={
                    "ContentType": file.content_type,
                },
            )
            return key
        except Exception as e:
            return str(e)
    
    def get_presigned_url(self, key: str, bucket_name: str) -> str:
        return self.client.generate_presigned_url(
            ClientMethod="get_object",
            Params={
                "Bucket": bucket_name,
                "Key": key,
            },
            ExpiresIn=900,  # 15 mins
        )
    
    def download_file(self, key: str, bucket_name: str) -> bytes | str:
        try:
            response = self.client.get_object(
                Bucket=bucket_name,
                Key=key
            )
            return response['Body'].read()
        except Exception as e:
            return str(e)
    
