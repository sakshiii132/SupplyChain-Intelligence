from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

BASE_URL = "/api/v1/decision-intelligence/scenarios"


def simulate(headers, name="Test scenario", inventory_change=0, lead_time_change=0):
    return client.post(
        f"{BASE_URL}/simulate",
        headers=headers,
        json={
            "scenario_name": name,
            "baseline": {
                "average_daily_demand": 10,
                "current_inventory": 100,
                "lead_time_days": 5,
                "safety_stock": 20,
            },
            "changes": {
                "inventory_change_units": inventory_change,
                "lead_time_change_days": lead_time_change,
            },
        },
    )


def test_analyst_can_simulate_scenario(analyst_headers):
    response = simulate(analyst_headers)

    assert response.status_code == 200, response.text

    data = response.json()
    assert data["scenario_name"] == "Test scenario"
    assert data["simulated"]["reorder_point"] == 70
    assert data["simulated"]["days_of_inventory"] == 10


def test_analyst_can_compare_scenarios(analyst_headers):
    baseline = simulate(
        analyst_headers,
        name="Baseline",
    )
    higher_inventory = simulate(
        analyst_headers,
        name="Higher inventory",
        inventory_change=100,
    )

    assert baseline.status_code == 200, baseline.text
    assert higher_inventory.status_code == 200, higher_inventory.text

    response = client.post(
        f"{BASE_URL}/compare",
        headers=analyst_headers,
        json={
            "scenarios": [
                baseline.json(),
                higher_inventory.json(),
            ]
        },
    )

    assert response.status_code == 200, response.text

    data = response.json()
    assert data["scenarios_compared"] == 2
    assert data["best_scenario"] == "Higher inventory"
    assert len(data["results"]) == 2


def test_analyst_can_analyze_business_impact(analyst_headers):
    scenario = simulate(
        analyst_headers,
        name="Additional stock",
        inventory_change=50,
    )

    assert scenario.status_code == 200, scenario.text

    response = client.post(
        f"{BASE_URL}/business-impact",
        headers=analyst_headers,
        json={
            "scenario": scenario.json(),
            "unit_cost": "100.00",
            "annual_carrying_cost_rate": 20,
        },
    )

    assert response.status_code == 200, response.text

    data = response.json()
    assert float(data["inventory_investment_change"]) == 5000
    assert float(data["annual_carrying_cost_change"]) == 1000
    assert data["inventory_units_change"] == 50


def test_decision_scenarios_reject_missing_authentication():
    response = client.post(
        f"{BASE_URL}/simulate",
        json={
            "scenario_name": "Unauthorized scenario",
            "baseline": {
                "average_daily_demand": 10,
                "current_inventory": 100,
                "lead_time_days": 5,
                "safety_stock": 20,
            },
        },
    )

    assert response.status_code == 401


def test_simulation_rejects_invalid_adjusted_lead_time(analyst_headers):
    response = simulate(
        analyst_headers,
        lead_time_change=-5,
    )

    assert response.status_code == 422
    assert "lead time" in response.json()["detail"].lower()
