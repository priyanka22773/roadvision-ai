from io import BytesIO

import numpy as np
import pytest
from PIL import Image

from app.core.config import get_settings
from app.services import annotate, detector, severity
from app.services.detector import Box


@pytest.fixture(autouse=True)
def temp_storage(tmp_path, monkeypatch):
    monkeypatch.setattr(get_settings(), "storage_dir", str(tmp_path))


@pytest.fixture
def fake_model(monkeypatch):
    boxes = [Box("D40", 0.9, 100, 100, 400, 400), Box("D00", 0.5, 0, 0, 50, 20)]
    monkeypatch.setattr(detector, "detect", lambda image: boxes)


def auth_header(client, email="a@example.com"):
    client.post("/api/v1/auth/register", json={"email": email, "password": "secret1234"})
    res = client.post("/api/v1/auth/login", data={"username": email, "password": "secret1234"})
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def upload(client, headers):
    buffer = BytesIO()
    Image.new("RGB", (800, 600), "gray").save(buffer, "PNG")
    res = client.post("/api/v1/images", headers=headers, files={"file": ("r.png", buffer.getvalue())})
    return res.json()["id"]


def test_severity_none_without_detections():
    assert severity.estimate_severity([]) == (0, "none")


def test_severity_known_values():
    assert severity.estimate_severity([("D40", 0.10, 1.0)]) == (30, "moderate")
    assert severity.estimate_severity([("D00", 0.01, 1.0)]) == (4, "low")
    assert severity.estimate_severity([("D40", 0.10, 1.0), ("D20", 0.10, 1.0)]) == (50, "high")


def test_low_confidence_counts_for_less():
    sure = severity.estimate_severity([("D40", 0.10, 0.9)])[0]
    unsure = severity.estimate_severity([("D40", 0.10, 0.3)])[0]
    assert unsure < sure


def test_severity_is_capped_at_100():
    assert severity.estimate_severity([("D40", 1.0, 1.0)] * 20)[0] == 100


def test_annotate_draws_and_returns_jpeg():
    import cv2
    image = np.full((300, 300, 3), 128, np.uint8)
    data = annotate.draw(image, [Box("D40", 0.9, 50, 50, 200, 200)])
    decoded = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    assert decoded.shape == image.shape
    assert not np.array_equal(decoded, image)


def test_analyze_stores_and_returns_results(client, fake_model):
    headers = auth_header(client)
    image_id = upload(client, headers)
    res = client.post(f"/api/v1/images/{image_id}/analyze", headers=headers)
    assert res.status_code == 200
    body = res.json()
    assert len(body["detections"]) == 2
    assert body["detections"][0]["damage_type"] == "Pothole"
    assert body["severity_level"] in {"low", "moderate", "high"}
    assert client.get(f"/api/v1/images/{image_id}/annotated", headers=headers).status_code == 200
    assert len(client.get("/api/v1/analyses", headers=headers).json()) == 1


def test_analyzing_again_replaces_result(client, fake_model):
    headers = auth_header(client)
    image_id = upload(client, headers)
    client.post(f"/api/v1/images/{image_id}/analyze", headers=headers)
    client.post(f"/api/v1/images/{image_id}/analyze", headers=headers)
    assert len(client.get("/api/v1/analyses", headers=headers).json()) == 1


def test_missing_model_gives_503(client, monkeypatch):
    def no_model(image):
        raise detector.ModelNotFound("Model file not found")
    monkeypatch.setattr(detector, "detect", no_model)
    headers = auth_header(client)
    image_id = upload(client, headers)
    assert client.post(f"/api/v1/images/{image_id}/analyze", headers=headers).status_code == 503


def test_other_user_cannot_analyze(client, fake_model):
    image_id = upload(client, auth_header(client))
    other = auth_header(client, "b@example.com")
    assert client.post(f"/api/v1/images/{image_id}/analyze", headers=other).status_code == 404


def test_analysis_before_running_is_404(client):
    headers = auth_header(client)
    image_id = upload(client, headers)
    assert client.get(f"/api/v1/images/{image_id}/analysis", headers=headers).status_code == 404
