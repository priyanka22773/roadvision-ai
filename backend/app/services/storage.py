"""File storage: local disk for development, Amazon S3 in production.

Everything else in the app calls save / read / delete and never needs to know
which one is in use. Credentials are not stored anywhere in our code: on an EC2
server, boto3 picks them up from the instance's IAM role automatically.
"""
from functools import lru_cache
from pathlib import Path
from uuid import uuid4

from app.core.config import get_settings

PREFIX = "images/"  # all objects live under this prefix in the bucket


@lru_cache
def _s3(region: str):
    import boto3  # imported late so local development never needs AWS

    return boto3.client("s3", region_name=region)


def _local(key: str) -> Path:
    return Path(get_settings().storage_dir) / key


def save(data: bytes) -> str:
    """Store the bytes under a random name and return that name."""
    key = f"{uuid4().hex}.jpg"
    s = get_settings()
    if s.storage_backend == "s3":
        _s3(s.aws_region).put_object(
            Bucket=s.s3_bucket, Key=PREFIX + key, Body=data,
            ContentType="image/jpeg", ServerSideEncryption="AES256",
        )
    else:
        path = _local(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return key


def read(key: str) -> bytes | None:
    """Return the file's bytes, or None if it does not exist."""
    s = get_settings()
    if s.storage_backend == "s3":
        client = _s3(s.aws_region)
        try:
            return client.get_object(Bucket=s.s3_bucket, Key=PREFIX + key)["Body"].read()
        except client.exceptions.NoSuchKey:
            return None
    path = _local(key)
    return path.read_bytes() if path.is_file() else None


def delete(key: str) -> None:
    s = get_settings()
    if s.storage_backend == "s3":
        _s3(s.aws_region).delete_object(Bucket=s.s3_bucket, Key=PREFIX + key)
    else:
        _local(key).unlink(missing_ok=True)
