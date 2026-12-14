from io import BytesIO

import pytest
from PIL import Image

from app.core.config import get_settings


@pytest.fixture(autouse=True)
def temp_storage(tmp_path, monkeypatch):
    monkeypatch.setattr(get_settings(), "storage_dir", str(tmp_path))


def auth_header(client, email="a@example.com"):
    client.post("/api/v1/auth/register", json={"email": email, "password": "secret1234"})
    res = client.post("/api/v1/auth/login", data={"username": email, "password": "secret1234"})
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def png(width=3000, height=1500):
    buffer = BytesIO()
    Image.new("RGB", (width, height), "gray").save(buffer, "PNG")
    return buffer.getvalue()


def upload(client, headers, data):
    return client.post("/api/v1/images", headers=headers, files={"file": ("road.png", data)})


def test_upload_resizes_and_lists(client):
    headers = auth_header(client)
    res = upload(client, headers, png())
    assert res.status_code == 201
    assert (res.json()["width"], res.json()["height"]) == (1920, 960)
    assert len(client.get("/api/v1/images", headers=headers).json()) == 1


def test_rejects_non_image(client):
    assert upload(client, auth_header(client), b"hello").status_code == 422


def test_requires_login(client):
    assert upload(client, {}, png(10, 10)).status_code == 401


def test_other_user_cannot_view(client):
    image_id = upload(client, auth_header(client), png(10, 10)).json()["id"]
    other = auth_header(client, "b@example.com")
    assert client.get(f"/api/v1/images/{image_id}/file", headers=other).status_code == 404
