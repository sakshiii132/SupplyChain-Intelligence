from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

BASE_URL = "/api/v1/optimization/inventory"


def test_analyst_can_get_optimization_summary(analyst_headers):
    response = client.get(
        f"{BASE_URL}/summary",
        headers=analyst_headers,
    )

    assert response.status_code == 200, response.text
    data = response.json()

    assert data["products_simulated"] == 500
    assert data["total_demand"] == 1844
    assert data["fulfilled_demand"] == 1330
    assert data["lost_sales"] == 514
    assert data["service_level_percentage"] >= 0
    assert data["service_level_percentage"] <= 100


def test_admin_can_get_optimization_summary(admin_headers):
    response = client.get(
        f"{BASE_URL}/summary",
        headers=admin_headers,
    )

    assert response.status_code == 200, response.text


def test_inventory_optimization_rejects_missing_authentication():
    response = client.get(f"{BASE_URL}/summary")

    assert response.status_code == 401


def test_analyst_can_get_paginated_recommendations(analyst_headers):
    response = client.get(
        f"{BASE_URL}/recommendations",
        params={"limit": 10, "offset": 0},
        headers=analyst_headers,
    )

    assert response.status_code == 200, response.text
    data = response.json()

    assert data["total"] == 500
    assert data["limit"] == 10
    assert data["offset"] == 0
    assert len(data["recommendations"]) == 10


def test_recommendations_can_be_filtered_by_category(analyst_headers):
    response = client.get(
        f"{BASE_URL}/recommendations",
        params={"category": "A", "limit": 20},
        headers=analyst_headers,
    )

    assert response.status_code == 200, response.text
    data = response.json()

    assert data["total"] == 130
    assert len(data["recommendations"]) <= 20
    assert all(
        item["abc_category"] == "A"
        for item in data["recommendations"]
    )


def test_recommendations_reject_invalid_category(analyst_headers):
    response = client.get(
        f"{BASE_URL}/recommendations",
        params={"category": "D"},
        headers=analyst_headers,
    )

    assert response.status_code == 422


def test_recommendation_can_be_retrieved_by_product_id(analyst_headers):
    listing = client.get(
        f"{BASE_URL}/recommendations",
        params={"limit": 1},
        headers=analyst_headers,
    )

    assert listing.status_code == 200, listing.text
    product_id = listing.json()["recommendations"][0]["product_id"]

    response = client.get(
        f"{BASE_URL}/recommendations/{product_id}",
        headers=analyst_headers,
    )

    assert response.status_code == 200, response.text
    assert response.json()["product_id"] == product_id


def test_unknown_product_recommendation_returns_404(analyst_headers):
    response = client.get(
        f"{BASE_URL}/recommendations/unknown-product-id",
        headers=analyst_headers,
    )

    assert response.status_code == 404


def test_analyst_can_get_sensitivity_analysis(analyst_headers):
    response = client.get(
        f"{BASE_URL}/sensitivity",
        headers=analyst_headers,
    )

    assert response.status_code == 200, response.text
    data = response.json()

    assert len(data["scenarios"]) == 5
    assert data["data_source"] == (
        "Historical Olist inventory optimization artifacts"
    )
    assert "not live warehouse" in data["note"]


def test_recommendations_reject_invalid_pagination(analyst_headers):
    response = client.get(
        f"{BASE_URL}/recommendations",
        params={"limit": 501},
        headers=analyst_headers,
    )

    assert response.status_code == 422
