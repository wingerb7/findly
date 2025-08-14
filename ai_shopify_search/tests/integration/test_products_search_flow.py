"""
Integratietest: basis productzoekflow via API met in-process SQLite en TestClient.
"""

import os

from fastapi.testclient import TestClient

# SQLite forceren om externe DB te vermijden
os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("SENTRY_DSN", "")

from main import app  # noqa: E402

client = TestClient(app)


def test_search_endpoint_happy_path():
    # Minimale query; backends kunnen fuzzy/vector fallbacken bij lege data
    payload = {"query": "shirt", "page": 1, "limit": 5, "similarity_threshold": 0.7}
    resp = client.post("/api/products/search", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert "results" in data
    assert "pagination" in data


def test_search_get_happy_path():
    resp = client.get(
        "/api/products/search-get", params={"query": "jeans", "page": 1, "limit": 5}
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "results" in data
    assert "pagination" in data
