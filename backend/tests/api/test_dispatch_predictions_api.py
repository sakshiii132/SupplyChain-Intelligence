from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

VALID_PAYLOAD = {
    "total_items": 3,
    "total_order_value": 450.0,
    "total_freight_value": 55.0,
    "average_item_price": 150.0,
    "seller_state": "SP",
    "seller_city": "sao paulo",
    "purchase_weekday": 2,
    "purchase_month": 6,
    "purchase_hour": 14,
    "deadline_gap_days": 5.0,
    "historical_order_count": 120,
    "historical_late_rate": 0.25,
    "historical_average_delay": 1.8,
}


def test_analyst_can_predict_dispatch_delay(analyst_headers):
    response = client.post(
        "/api/v1/predictions/dispatch-delay",
        json=VALID_PAYLOAD,
        headers=analyst_headers,
    )

    assert response.status_code == 200, response.text

    data = response.json()

    assert isinstance(data["predicted_dispatch_late"], bool)
    assert 0 <= data["late_probability"] <= 1
    assert data["classification_threshold"] == 0.5500000000000002
    assert data["model_name"] == "Random Forest"
    assert data["model_task"] == "Supplier dispatch delay prediction"
    assert "precision" in data["prediction_note"].lower()


def test_admin_can_predict_dispatch_delay(admin_headers):
    response = client.post(
        "/api/v1/predictions/dispatch-delay",
        json=VALID_PAYLOAD,
        headers=admin_headers,
    )

    assert response.status_code == 200, response.text


def test_dispatch_prediction_rejects_missing_authentication():
    response = client.post(
        "/api/v1/predictions/dispatch-delay",
        json=VALID_PAYLOAD,
    )

    assert response.status_code == 401


def test_dispatch_prediction_rejects_invalid_features(analyst_headers):
    payload = VALID_PAYLOAD.copy()
    payload["purchase_month"] = 13

    response = client.post(
        "/api/v1/predictions/dispatch-delay",
        json=payload,
        headers=analyst_headers,
    )

    assert response.status_code == 422


def test_dispatch_prediction_rejects_unexpected_fields(analyst_headers):
    payload = VALID_PAYLOAD.copy()
    payload["unexpected_feature"] = 100

    response = client.post(
        "/api/v1/predictions/dispatch-delay",
        json=payload,
        headers=analyst_headers,
    )

    assert response.status_code == 422
