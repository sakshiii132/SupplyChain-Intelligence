from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

BASE_URL = "/api/v1/decision-intelligence/recommendations"


def test_analyst_can_get_decision_recommendations(analyst_headers):
    response = client.get(
        BASE_URL,
        headers=analyst_headers,
    )

    assert response.status_code == 200, response.text

    data = response.json()

    assert "total_recommendations" in data
    assert "recommendations" in data
    assert "generated_by" in data

    assert data["total_recommendations"] == len(data["recommendations"])

    priority_total = (
        data["critical_count"]
        + data["high_count"]
        + data["medium_count"]
        + data["low_count"]
    )

    assert priority_total == data["total_recommendations"]


def test_decision_recommendations_reject_missing_authentication():
    response = client.get(BASE_URL)

    assert response.status_code == 401
