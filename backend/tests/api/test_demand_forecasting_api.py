from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

VALID_PAYLOAD = {
    "horizon_days": 14,
}


def test_analyst_can_forecast_demand(analyst_headers):
    response = client.post(
        "/api/v1/forecasts/demand",
        json=VALID_PAYLOAD,
        headers=analyst_headers,
    )

    assert response.status_code == 200, response.text

    data = response.json()

    assert data["model_name"] == "Linear Regression"
    assert data["model_task"] == "Daily aggregate demand forecasting"
    assert data["horizon_days"] == 14
    assert len(data["forecast"]) == 14
    assert data["history_end_date"] == "2018-08-24"
    assert data["forecast"][0]["date"] == "2018-08-25"
    assert data["forecast"][-1]["date"] == "2018-09-07"
    assert all(item["predicted_demand"] >= 0 for item in data["forecast"])
    assert "historical demonstration model" in data["prediction_note"]


def test_admin_can_forecast_demand(admin_headers):
    response = client.post(
        "/api/v1/forecasts/demand",
        json=VALID_PAYLOAD,
        headers=admin_headers,
    )

    assert response.status_code == 200, response.text


def test_demand_forecasting_rejects_missing_authentication():
    response = client.post(
        "/api/v1/forecasts/demand",
        json=VALID_PAYLOAD,
    )

    assert response.status_code == 401


def test_demand_forecasting_rejects_invalid_horizon(analyst_headers):
    payload = {"horizon_days": 31}

    response = client.post(
        "/api/v1/forecasts/demand",
        json=payload,
        headers=analyst_headers,
    )

    assert response.status_code == 422


def test_demand_forecasting_rejects_unexpected_fields(analyst_headers):
    payload = VALID_PAYLOAD.copy()
    payload["unexpected_feature"] = 100

    response = client.post(
        "/api/v1/forecasts/demand",
        json=payload,
        headers=analyst_headers,
    )

    assert response.status_code == 422


def test_demand_forecasting_uses_default_horizon(analyst_headers):
    response = client.post(
        "/api/v1/forecasts/demand",
        json={},
        headers=analyst_headers,
    )

    assert response.status_code == 200, response.text
    assert response.json()["horizon_days"] == 14
    assert len(response.json()["forecast"]) == 14
