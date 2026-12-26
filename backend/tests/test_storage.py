"""S3 code tested against moto, a fake S3 that runs in memory (no AWS account)."""
from io import BytesIO

import boto3
import pytest
from moto import mock_aws
from PIL import Image

from app.core.config import get_settings
from app.services import detector, storage
from app.services.detector import Box

BUCKET, REGION = "test-bucket", "ap-south-1"


@pytest.fixture
def s3(monkeypatch):
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    with mock_aws():
        client = boto3.client("s3", region_name=REGION)
        client.create_bucket(Bucket=BUCKET, CreateBucketConfiguration={"LocationConstraint": REGION})
        settings = get_settings()
        monkeypatch.setattr(settings, "storage_backend", "s3")
        monkeypatch.setattr(settings, "s3_bucket", BUCKET)
        monkeypatch.setattr(settings, "aws_region", REGION)
        storage._s3.cache_clear()
        yield client
        storage._s3.cache_clear()


def test_save_read_delete_roundtrip(s3):
    key = storage.save(b"hello")
    assert storage.read(key) == b"hello"
    storage.delete(key)
    assert storage.read(key) is None


def test_missing_file_returns_none(s3):
    assert storage.read("nothing-here.jpg") is None


def test_objects_are_encrypted_and_prefixed(s3):
    key = storage.save(b"data")
    head = s3.head_object(Bucket=BUCKET, Key="images/" + key)
    assert head["ServerSideEncryption"] == "AES256"


def test_s3_without_bucket_is_rejected():
    from app.core.config import Settings
    with pytest.raises(ValueError):
        Settings(storage_backend="s3", s3_bucket="", jwt_secret="x" * 40)


def test_upload_and_analyze_through_s3(client, s3, monkeypatch):
    monkeypatch.setattr(detector, "detect", lambda image: [Box("D40", 0.9, 10, 10, 200, 200)])
    client.post("/api/v1/auth/register", json={"email": "s@example.com", "password": "secret1234"})
    token = client.post("/api/v1/auth/login", data={"username": "s@example.com", "password": "secret1234"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    buffer = BytesIO()
    Image.new("RGB", (400, 300), "gray").save(buffer, "PNG")
    image_id = client.post("/api/v1/images", headers=headers, files={"file": ("r.png", buffer.getvalue())}).json()["id"]
    assert client.post(f"/api/v1/images/{image_id}/analyze", headers=headers).status_code == 200
    assert client.get(f"/api/v1/images/{image_id}/file", headers=headers).status_code == 200
    assert client.get(f"/api/v1/images/{image_id}/annotated", headers=headers).status_code == 200
    keys = [o["Key"] for o in s3.list_objects_v2(Bucket=BUCKET)["Contents"]]
    assert len(keys) == 2 and all(k.startswith("images/") for k in keys)
