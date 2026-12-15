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


def test_create_read_update_delete_supplier():
    code = f"SUP-{uuid4().hex[:10]}"

    create_response = client.post(
        "/api/v1/suppliers/",
        json={
            "code": code,
            "name": "API Test Supplier",
            "contact_email": "supplier-test@example.com",
            "country": "India",
            "lead_time_days": 7,
            "reliability_score": "95.50",
            "is_active": True,
        },
    )

    assert create_response.status_code == 201, create_response.text

    supplier = create_response.json()
    supplier_id = supplier["id"]

    assert supplier["code"] == code
    assert supplier["name"] == "API Test Supplier"

    read_response = client.get(f"/api/v1/suppliers/{supplier_id}")

    assert read_response.status_code == 200
    assert read_response.json()["id"] == supplier_id

    update_response = client.patch(
        f"/api/v1/suppliers/{supplier_id}",
        json={
            "name": "Updated Test Supplier",
            "lead_time_days": 5,
        },
    )

    assert update_response.status_code == 200
    assert update_response.json()["name"] == "Updated Test Supplier"
    assert update_response.json()["lead_time_days"] == 5

    delete_response = client.delete(f"/api/v1/suppliers/{supplier_id}")

    assert delete_response.status_code == 204


def test_supplier_not_found():
    response = client.get("/api/v1/suppliers/999999999")
    assert response.status_code == 404


def test_supplier_list():
    response = client.get("/api/v1/suppliers/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_supplier_pagination_validation():
    response = client.get("/api/v1/suppliers/?limit=500")

    assert response.status_code == 422


def test_analyst_can_read_suppliers(analyst_headers):
    analyst_client = TestClient(app, headers=analyst_headers)

    response = analyst_client.get("/api/v1/suppliers/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_analyst_cannot_create_supplier(analyst_headers):
    analyst_client = TestClient(app, headers=analyst_headers)

    response = analyst_client.post(
        "/api/v1/suppliers/",
        json={
            "code": f"ANALYST-SUP-{uuid4().hex[:10]}",
            "name": "Analyst Restricted Supplier",
            "contact_email": "analyst-test@example.com",
            "country": "India",
            "lead_time_days": 7,
            "reliability_score": "90.00",
            "is_active": True,
        },
    )

    assert response.status_code == 403
