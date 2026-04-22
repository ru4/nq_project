# storage.py
from django.core.cache import cache
from storages.backends.s3boto3 import S3Boto3Storage
from botocore.exceptions import ClientError

class CachedS3Storage(S3Boto3Storage):
    def url(self, name, parameters=None, expire=None, http_method=None):
        cache_key = f"signed_url_{name}"
        cached_url = cache.get(cache_key)
        if cached_url:
            return cached_url
        
        url = super().url(name, parameters=parameters, expire=expire, http_method=http_method)
        cache.set(cache_key, url, timeout=55 * 60)
        return url
    
    def exists(self, name):
        try:
            return super().exists(name)
        except ClientError as e:
            if e.response['Error']['Code'] in ('403', 'Forbidden'):
                return False  # treat as not existing → django will rename the file
            raise
        