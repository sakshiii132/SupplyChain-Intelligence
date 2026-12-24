from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

BASE_URL = "/api/v1/explainability/demand"

FEATURES = {
    "day_of_week": 2,
    "day_of_month": 15,
    "month": 6,
    "day_of_year": 166,
    "is_weekend": 0,
    "lag_1": 100,
    "lag_7": 110,
    "lag_14": 105,
    "lag_28": 95,
    "rolling_mean_7": 102,
    "rolling_mean_14": 104,
    "rolling_mean_28": 100,
}


def test_analyst_can_get_demand_model_explanation(analyst_headers):
    response = client.get(
        f"{BASE_URL}/model",
        headers=analyst_headers,
    )

    assert response.status_code == 200, response.text

    data = response.json()
    assert data["model_type"] == "LinearRegression"
    assert data["feature_count"] == 12
    assert len(data["top_features"]) == 5
    assert data["explanation_method"] == "Linear regression coefficients"


def test_analyst_can_explain_individual_prediction(analyst_headers):
    response = client.post(
        f"{BASE_URL}/prediction",
        headers=analyst_headers,
        json=FEATURES,
    )

    assert response.status_code == 200, response.text

    data = response.json()
    assert len(data["contributions"]) == 12
    assert data["explanation_method"] == "Linear feature contributions"
    assert data["reconstruction_error"] < 1e-6

    assert abs(
        data["predicted_demand"] - data["reconstructed_prediction"]
    ) < 1e-6


def test_explainability_rejects_missing_authentication():
    response = client.get(f"{BASE_URL}/model")

    assert response.status_code == 401


def test_prediction_explanation_rejects_missing_features(analyst_headers):
    response = client.post(
        f"{BASE_URL}/prediction",
        headers=analyst_headers,
        json={"lag_1": 100},
    )

    assert response.status_code == 422
