from uuid import uuid4

import pytest
from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)


@pytest.fixture(autouse=True)
def authenticate_as_admin(admin_headers):
    client.headers.update(admin_headers)
    yield
    client.headers.clear()


def test_create_and_read_product():
    sku = f"API-TEST-{uuid4().hex[:12]}"

    response = client.post(
        "/api/v1/products/",
        json={
            "sku": sku,
            "name": "API Test Product",
            "category": "Testing",
            "unit_of_measure": "unit",
            "is_active": True,
        },
    )

    assert response.status_code == 201, response.text

    product = response.json()
    product_id = product["id"]

    assert product["sku"] == sku
    assert product["name"] == "API Test Product"

    read_response = client.get(f"/api/v1/products/{product_id}")

    assert read_response.status_code == 200
    assert read_response.json()["id"] == product_id

    delete_response = client.delete(f"/api/v1/products/{product_id}")

    assert delete_response.status_code == 204

    verify_response = client.get(f"/api/v1/products/{product_id}")

    assert verify_response.status_code == 200
    assert verify_response.json()["is_active"] is False


def test_product_not_found():
    response = client.get("/api/v1/products/999999999")
    assert response.status_code == 404


def test_product_list():
    response = client.get("/api/v1/products/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_analyst_can_read_products(analyst_headers):
    analyst_client = TestClient(app, headers=analyst_headers)

    response = analyst_client.get("/api/v1/products/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_analyst_cannot_create_product(analyst_headers):
    analyst_client = TestClient(app, headers=analyst_headers)

    response = analyst_client.post(
        "/api/v1/products/",
        json={
            "sku": f"ANALYST-TEST-{uuid4().hex[:12]}",
            "name": "Analyst Restricted Product",
            "category": "Testing",
            "unit_of_measure": "unit",
            "is_active": True,
        },
    )

    assert response.status_code == 403

def test_unauthenticated_user_cannot_read_products():
    anonymous_client = TestClient(app)
    response = anonymous_client.get("/api/v1/products/")
    assert response.status_code == 401
