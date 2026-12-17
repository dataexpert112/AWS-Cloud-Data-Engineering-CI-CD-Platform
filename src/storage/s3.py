"""AWS S3 data lake abstraction."""

from typing import Protocol


class S3Client(Protocol):
    def put_object(self, **kwargs): ...


class S3DataLake:
    def __init__(self, bucket: str, client):
        self.bucket = bucket
        self.client = client

    def upload_bytes(self, key: str, data: bytes, content_type: str = "application/octet-stream"):
        return self.client.put_object(
            Bucket=self.bucket, Key=key, Body=data, ContentType=content_type,
            ServerSideEncryption="aws:kms",
        )

    def upload_text(self, key: str, text: str):
        return self.upload_bytes(key, text.encode("utf-8"), "text/plain")
