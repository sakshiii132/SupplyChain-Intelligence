import pytest
from app.main import app
from fastapi.testclient import TestClient
from starlette.middleware.cors import CORSMiddleware


@pytest.fixture
def cors_client(monkeypatch):
    cors_middleware = next(
        middleware
        for middleware in app.user_middleware
        if middleware.cls is CORSMiddleware
    )

    monkeypatch.setitem(
        cors_middleware.kwargs,
        "allow_origins",
        ["http://localhost:5173"],
    )

    app.middleware_stack = None

    with TestClient(app) as client:
        yield client

    app.middleware_stack = None


def test_trusted_origin_is_allowed(cors_client):
    response = cors_client.options(
        "/",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert (
        response.headers["access-control-allow-origin"]
        == "http://localhost:5173"
    )


def test_untrusted_origin_is_rejected(cors_client):
    response = cors_client.options(
        "/",
        headers={
            "Origin": "https://malicious.example",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


def test_cors_does_not_allow_credentials(cors_client):
    response = cors_client.options(
        "/",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert (
        response.headers.get("access-control-allow-credentials")
        != "true"
    )
