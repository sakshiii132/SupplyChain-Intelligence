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


def create_test_supplier():
    response = client.post(
        "/api/v1/suppliers/",
        json={
            "code": f"SUP-{uuid4().hex[:10]}",
            "name": "Delivery API Test Supplier",
            "country": "India",
            "lead_time_days": 7,
            "reliability_score": "95.50",
            "is_active": True,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def create_test_delivery(supplier_id):
    response = client.post(
        f"/api/v1/suppliers/{supplier_id}/deliveries/",
        json={
            "purchase_order_number": f"PO-{uuid4().hex[:10]}",
            "order_date": "2026-12-01",
            "expected_delivery_date": "2026-12-05",
            "quantity_ordered": 100,
            "quantity_received": 0,
            "status": "pending",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_supplier_delivery_lifecycle():
    supplier_id = create_test_supplier()
    delivery = create_test_delivery(supplier_id)
    delivery_id = delivery["id"]

    assert delivery["status"] == "pending"
    assert delivery["quantity_ordered"] == 100
    assert delivery["quantity_received"] == 0

    list_response = client.get(f"/api/v1/suppliers/{supplier_id}/deliveries/")
    assert list_response.status_code == 200
    assert any(item["id"] == delivery_id for item in list_response.json())

    detail_response = client.get(f"/api/v1/suppliers/{supplier_id}/deliveries/{delivery_id}")
    assert detail_response.status_code == 200
    assert detail_response.json()["id"] == delivery_id

    partial_response = client.patch(
        f"/api/v1/suppliers/{supplier_id}/deliveries/{delivery_id}",
        json={
            "quantity_received": 40,
            "status": "partially_received",
        },
    )
    assert partial_response.status_code == 200, partial_response.text
    assert partial_response.json()["quantity_received"] == 40
    assert partial_response.json()["status"] == "partially_received"

    delivered_response = client.patch(
        f"/api/v1/suppliers/{supplier_id}/deliveries/{delivery_id}",
        json={
            "quantity_received": 100,
            "status": "delivered",
            "actual_delivery_date": "2026-12-06",
        },
    )
    assert delivered_response.status_code == 200, delivered_response.text
    assert delivered_response.json()["status"] == "delivered"
    assert delivered_response.json()["quantity_received"] == 100


def test_supplier_delivery_status_filter():
    supplier_id = create_test_supplier()
    create_test_delivery(supplier_id)

    response = client.get(f"/api/v1/suppliers/{supplier_id}/deliveries/?status=pending")

    assert response.status_code == 200
    assert all(item["status"] == "pending" for item in response.json())


def test_supplier_delivery_invalid_data():
    supplier_id = create_test_supplier()

    response = client.post(
        f"/api/v1/suppliers/{supplier_id}/deliveries/",
        json={
            "purchase_order_number": "PO-INVALID",
            "order_date": "2026-12-05",
            "expected_delivery_date": "2026-12-01",
            "quantity_ordered": 0,
            "quantity_received": 0,
            "status": "pending",
        },
    )

    assert response.status_code == 422


def test_supplier_delivery_rejects_null_required_update_fields():
    supplier_id = create_test_supplier()
    delivery = create_test_delivery(supplier_id)
    delivery_id = delivery["id"]

    for field in (
        "expected_delivery_date",
        "quantity_received",
        "status",
    ):
        response = client.patch(
            f"/api/v1/suppliers/{supplier_id}/deliveries/{delivery_id}",
            json={field: None},
        )
        assert response.status_code == 422, f"{field} accepted null: {response.text}"


def test_supplier_delivery_not_found():
    supplier_id = create_test_supplier()

    response = client.get(f"/api/v1/suppliers/{supplier_id}/deliveries/999999999")
    assert response.status_code == 404


def test_supplier_delivery_wrong_supplier():
    supplier_id = create_test_supplier()
    other_supplier_id = create_test_supplier()
    delivery = create_test_delivery(supplier_id)

    response = client.get(f"/api/v1/suppliers/{other_supplier_id}/deliveries/{delivery['id']}")
    assert response.status_code == 404


def test_supplier_delivery_pagination_validation():
    supplier_id = create_test_supplier()

    response = client.get(f"/api/v1/suppliers/{supplier_id}/deliveries/?limit=500")
    assert response.status_code == 422


def test_supplier_performance_analytics():
    supplier_id = create_test_supplier()

    delivery_records = [
        {
            "purchase_order_number": "PO-PERF-001",
            "order_date": "2026-12-01",
            "expected_delivery_date": "2026-12-05",
            "actual_delivery_date": "2026-12-05",
            "quantity_ordered": 100,
            "quantity_received": 100,
            "status": "delivered",
        },
        {
            "purchase_order_number": "PO-PERF-002",
            "order_date": "2026-12-01",
            "expected_delivery_date": "2026-12-05",
            "actual_delivery_date": "2026-12-08",
            "quantity_ordered": 200,
            "quantity_received": 200,
            "status": "delivered",
        },
        {
            "purchase_order_number": "PO-PERF-003",
            "order_date": "2026-12-01",
            "expected_delivery_date": "2026-12-10",
            "quantity_ordered": 100,
            "quantity_received": 0,
            "status": "pending",
        },
        {
            "purchase_order_number": "PO-PERF-004",
            "order_date": "2026-12-01",
            "expected_delivery_date": "2026-12-10",
            "quantity_ordered": 100,
            "quantity_received": 40,
            "status": "partially_received",
        },
        {
            "purchase_order_number": "PO-PERF-005",
            "order_date": "2026-12-01",
            "expected_delivery_date": "2026-12-10",
            "quantity_ordered": 50,
            "quantity_received": 0,
            "status": "cancelled",
        },
    ]

    for record in delivery_records:
        response = client.post(
            f"/api/v1/suppliers/{supplier_id}/deliveries/",
            json=record,
        )
        assert response.status_code == 201, response.text

    response = client.get(f"/api/v1/suppliers/{supplier_id}/performance")

    assert response.status_code == 200, response.text

    result = response.json()

    assert result["total_orders"] == 5
    assert result["completed_orders"] == 2
    assert result["pending_orders"] == 1
    assert result["partially_received_orders"] == 1
    assert result["cancelled_orders"] == 1

    assert result["on_time_deliveries"] == 1
    assert result["late_deliveries"] == 1
    assert result["on_time_delivery_rate"] == 50.0
    assert result["average_delay_days"] == 1.5

    assert result["total_ordered_quantity"] == 500
    assert result["total_received_quantity"] == 340
    assert result["quantity_fulfilment_rate"] == 68.0


def test_supplier_performance_without_deliveries():
    supplier_id = create_test_supplier()

    response = client.get(f"/api/v1/suppliers/{supplier_id}/performance")

    assert response.status_code == 200, response.text

    result = response.json()

    assert result["total_orders"] == 0
    assert result["completed_orders"] == 0
    assert result["on_time_delivery_rate"] is None
    assert result["average_delay_days"] is None
    assert result["quantity_fulfilment_rate"] is None


def test_supplier_performance_supplier_not_found():
    response = client.get("/api/v1/suppliers/999999999/performance")

    assert response.status_code == 404


def create_delivered_risk_test_record(supplier_id, actual_date):
    response = client.post(
        f"/api/v1/suppliers/{supplier_id}/deliveries/",
        json={
            "purchase_order_number": f"PO-RISK-{uuid4().hex[:10]}",
            "order_date": "2026-12-01",
            "expected_delivery_date": "2026-12-05",
            "actual_delivery_date": actual_date,
            "quantity_ordered": 100,
            "quantity_received": 100,
            "status": "delivered",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_supplier_risk_reliable_supplier():
    supplier_id = create_test_supplier()

    for _ in range(5):
        create_delivered_risk_test_record(
            supplier_id,
            "2026-12-05",
        )

    response = client.get(f"/api/v1/suppliers/{supplier_id}/risk")

    assert response.status_code == 200, response.text

    result = response.json()

    assert result["risk_score"] == 0
    assert result["risk_level"] == "low"
    assert result["confidence"] == "based_on_minimum_history"
    assert result["completed_deliveries"] == 5


def test_supplier_risk_high_risk_supplier():
    supplier_id = create_test_supplier()

    for _ in range(5):
        create_delivered_risk_test_record(
            supplier_id,
            "2027-01-04",
        )

    response = client.get(f"/api/v1/suppliers/{supplier_id}/risk")

    assert response.status_code == 200, response.text

    result = response.json()

    assert result["risk_score"] == 60
    assert result["risk_level"] == "high"
    assert result["completed_deliveries"] == 5
    assert result["risk_factors"]["late_delivery_penalty"] == 100


def test_supplier_risk_without_completed_deliveries():
    supplier_id = create_test_supplier()
    create_test_delivery(supplier_id)

    response = client.get(f"/api/v1/suppliers/{supplier_id}/risk")

    assert response.status_code == 200, response.text

    result = response.json()

    assert result["risk_score"] is None
    assert result["risk_level"] == "insufficient_data"
    assert result["confidence"] == "insufficient_data"


def test_supplier_risk_supplier_not_found():
    response = client.get("/api/v1/suppliers/999999999/risk")

    assert response.status_code == 404


def test_analyst_can_read_supplier_deliveries(analyst_headers):
    supplier_id = create_test_supplier()
    analyst_client = TestClient(app, headers=analyst_headers)

    response = analyst_client.get(
        f"/api/v1/suppliers/{supplier_id}/deliveries/"
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_analyst_cannot_create_supplier_delivery(analyst_headers):
    supplier_id = create_test_supplier()
    analyst_client = TestClient(app, headers=analyst_headers)

    response = analyst_client.post(
        f"/api/v1/suppliers/{supplier_id}/deliveries/",
        json={
            "purchase_order_number": f"PO-ANALYST-{uuid4().hex[:10]}",
            "order_date": "2026-12-01",
            "expected_delivery_date": "2026-12-05",
            "quantity_ordered": 100,
            "quantity_received": 0,
            "status": "pending",
        },
    )

    assert response.status_code == 403
