"""Offline tests for the preview edition."""

from __future__ import annotations

import base64
import json

from fastapi.testclient import TestClient

from x402_data_api.app import app
from x402_data_api.mock_client import mock_payment_header

client = TestClient(app)


def test_health_and_catalog_are_free():
    assert client.get("/health").json() == {"status": "ok", "edition": "preview"}
    catalog = client.get("/v1/catalog")
    assert catalog.status_code == 200
    paths = {feed["path"] for feed in catalog.json()["feeds"]}
    assert paths == {"/v1/feeds/weather", "/v1/feeds/news"}


def test_unpaid_request_returns_402_with_requirements():
    for path in ("/v1/feeds/weather", "/v1/feeds/news"):
        response = client.get(path)
        assert response.status_code == 402
        body = response.json()
        assert body["x402Version"] == 1
        option = body["accepts"][0]
        assert option["scheme"] == "exact"
        assert option["network"] == "preview-mock-network"
        assert option["resource"] == path
        assert "items" not in body


def test_mock_payment_unlocks_sample_data():
    for name in ("weather", "news"):
        path = f"/v1/feeds/{name}"
        response = client.get(path, headers={"X-PAYMENT": mock_payment_header(path)})
        assert response.status_code == 200
        body = response.json()
        assert body["feed"] == name
        assert body["sample"] is True
        assert len(body["items"]) == 3
        receipt = json.loads(base64.b64decode(response.headers["X-PAYMENT-RESPONSE"]))
        assert receipt["success"] is True
        assert response.headers["Cache-Control"] == "private, no-store"


def test_invalid_payment_header_is_rejected():
    response = client.get("/v1/feeds/weather", headers={"X-PAYMENT": "not-base64!!"})
    assert response.status_code == 402
    assert "not valid base64" in response.json()["error"]

    wrong = base64.b64encode(
        json.dumps(
            {
                "x402Version": 1,
                "scheme": "exact",
                "network": "preview-mock-network",
                "payload": {"mockToken": "wrong", "resource": "/v1/feeds/weather"},
            }
        ).encode()
    ).decode()
    response = client.get("/v1/feeds/weather", headers={"X-PAYMENT": wrong})
    assert response.status_code == 402
    assert "items" not in response.json()


def test_payment_for_another_resource_is_rejected():
    header = mock_payment_header("/v1/feeds/news")
    response = client.get("/v1/feeds/weather", headers={"X-PAYMENT": header})
    assert response.status_code == 402
    assert "different resource" in response.json()["error"]


def test_oversized_or_deeply_nested_header_is_rejected():
    deep = base64.b64encode(("[" * 5000 + "]" * 5000).encode()).decode()
    for header in ("A" * 10000, deep):
        response = client.get("/v1/feeds/weather", headers={"X-PAYMENT": header})
        assert response.status_code in (400, 402)
