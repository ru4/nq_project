# storage.py

from urllib.parse import quote

import boto3
from botocore.client import Config
from django.conf import settings
from django.core.cache import cache
from storages.backends.s3boto3 import S3Boto3Storage
from botocore.exceptions import ClientError


class CachedS3Storage(S3Boto3Storage):

    def url(self, name, parameters=None, expire=None, http_method=None):
        """
        Normal S3 operations:
            Django -> http://minio:9000

        Presigned URLs:
            Browser -> https://media.example.com -> Cloudflare -> MinIO
        """

        cache_key = f"signed_url_{name}"

        cached_url = cache.get(cache_key)
        if cached_url:
            return cached_url

        expire = expire or getattr(
            settings,
            "AWS_QUERYSTRING_EXPIRE",
            3600,
        )

        # This client is ONLY used to generate the presigned URL.
        public_s3 = boto3.client(
            "s3",
            endpoint_url=settings.AWS_S3_PUBLIC_ENDPOINT_URL,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=getattr(
                settings,
                "AWS_S3_REGION_NAME",
                "us-east-1",
            ),
            config=Config(
                signature_version="s3v4",
                s3={
                    "addressing_style": "path",
                },
            ),
        )

        url = public_s3.generate_presigned_url(
            ClientMethod="get_object",
            Params={
                "Bucket": self.bucket_name,
                "Key": name,
            },
            ExpiresIn=expire,
        )

        cache.set(
            cache_key,
            url,
            timeout=min(expire - 60, 55 * 60),
        )

        return url

    def exists(self, name):
        try:
            return super().exists(name)
        except ClientError as e:
            if e.response["Error"]["Code"] in ("403", "Forbidden"):
                return False
            raise