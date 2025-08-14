"""
Smoke tests: snelle checks om te valideren dat de app start en kernendpoints leven.
Deze suite vermijdt externe dependencies door SQLite te forceren vóór import van de app.
"""

import os

# Forceer in-proces, dependency-arme setup
os.environ.setdefault("DATABASE_URL", "sqlite://")
# Sentry en externe tracing uit tijdens smoke tests
os.environ.setdefault("SENTRY_DSN", "")

from fastapi.testclient import TestClient  # noqa: E402
from main import app  # noqa: E402

client = TestClient(app)


def test_app_imports():
    assert app is not None


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data.get("status") == "healthy"


def test_docs_available():
    # FastAPI docs UI
    response = client.get("/docs")
    assert response.status_code == 200


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data.get("docs") == "/docs"
    assert data.get("health") == "/health"


def test_benchmark_health_endpoint():
    # Endpoint bestaat en retourneert JSON (ook al is de service not_implemented)
    response = client.get("/api/benchmark/health")
    assert response.status_code == 200
    assert isinstance(response.json(), dict)
