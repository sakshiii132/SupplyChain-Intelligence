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


def test_create_read_update_delete_warehouse():
    code = f"WH-{uuid4().hex[:10]}"

    create_response = client.post(
        "/api/v1/warehouses/",
        json={
            "code": code,
            "name": "API Test Warehouse",
            "city": "Mumbai",
            "country": "India",
            "is_active": True,
        },
    )

    assert create_response.status_code == 201, create_response.text

    warehouse = create_response.json()
    warehouse_id = warehouse["id"]

    assert warehouse["code"] == code

    read_response = client.get(f"/api/v1/warehouses/{warehouse_id}")

    assert read_response.status_code == 200
    assert read_response.json()["name"] == "API Test Warehouse"

    update_response = client.patch(
        f"/api/v1/warehouses/{warehouse_id}",
        json={"name": "Updated Test Warehouse"},
    )

    assert update_response.status_code == 200
    assert update_response.json()["name"] == "Updated Test Warehouse"

    delete_response = client.delete(f"/api/v1/warehouses/{warehouse_id}")

    assert delete_response.status_code == 204

    verify_response = client.get(f"/api/v1/warehouses/{warehouse_id}")

    assert verify_response.status_code == 200
    assert verify_response.json()["is_active"] is False


def test_warehouse_not_found():
    response = client.get("/api/v1/warehouses/999999999")
    assert response.status_code == 404


def test_warehouse_list():
    response = client.get("/api/v1/warehouses/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_warehouse_pagination_validation():
    response = client.get("/api/v1/warehouses/?limit=500")

    assert response.status_code == 422


def test_analyst_can_read_warehouses(analyst_headers):
    analyst_client = TestClient(app, headers=analyst_headers)

    response = analyst_client.get("/api/v1/warehouses/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_analyst_cannot_create_warehouse(analyst_headers):
    analyst_client = TestClient(app, headers=analyst_headers)

    response = analyst_client.post(
        "/api/v1/warehouses/",
        json={
            "code": f"ANALYST-WH-{uuid4().hex[:10]}",
            "name": "Analyst Restricted Warehouse",
            "city": "Mumbai",
            "country": "India",
            "is_active": True,
        },
    )

    assert response.status_code == 403
