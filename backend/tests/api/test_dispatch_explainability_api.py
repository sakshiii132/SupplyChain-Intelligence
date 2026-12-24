import pytest
from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

BASE_URL = "/api/v1/explainability/dispatch/model"


def test_analyst_can_get_dispatch_model_explanation(analyst_headers):
    response = client.get(
        BASE_URL,
        headers=analyst_headers,
    )

    assert response.status_code == 200, response.text

    data = response.json()

    assert data["model_name"] == "Random Forest"
    assert data["original_feature_count"] == 13
    assert data["transformed_feature_count"] == 499
    assert len(data["top_features"]) == 5

    assert data["classification_threshold"] == pytest.approx(0.55)

    assert sum(
        item["importance"]
        for item in data["top_features"]
    ) <= 1.0


def test_dispatch_explainability_rejects_missing_authentication():
    response = client.get(BASE_URL)

    assert response.status_code == 401


def test_dispatch_explainability_has_documented_limitations(
    analyst_headers,
):
    response = client.get(
        BASE_URL,
        headers=analyst_headers,
    )

    assert response.status_code == 200, response.text

    limitations = response.json()["limitations"].lower()

    assert "causality" in limitations
    assert "individual predictions" in limitations
