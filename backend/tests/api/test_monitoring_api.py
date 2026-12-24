from app.api.v1.endpoints import monitoring as monitoring_endpoint
from app.main import app
from fastapi.testclient import TestClient


def test_performance_monitoring_endpoint(monkeypatch, admin_headers):
    expected = {
        "model": "LinearRegression",
        "evaluation_source": "Saved chronological test predictions",
        "observations": 110,
        "mae": 41.2323,
        "rmse": 50.6098,
        "r2": 0.6936,
        "mape_pct": 85.0065,
        "wape_pct": 18.9384,
        "prediction_bias": 8.8178,
        "actual_mean": 217.7182,
        "predicted_mean": 226.536,
        "status": "baseline_recorded",
        "note": "Historical test-set evaluation.",
    }

    monkeypatch.setattr(
        monitoring_endpoint.PerformanceMonitor,
        "evaluate",
        lambda self: expected,
    )

    with TestClient(app, headers=admin_headers) as client:
        response = client.get("/api/v1/monitoring/performance")

    assert response.status_code == 200
    assert response.json() == expected


def test_demand_drift_endpoint(monkeypatch, admin_headers):
    expected = {
        "metric": "Daily demand distribution drift",
        "reference_observations": 510,
        "current_observations": 220,
        "reference_mean": 114.1431,
        "current_mean": 247.4409,
        "mean_shift_pct": 116.7812,
        "reference_std": 107.4235,
        "current_std": 82.4724,
        "psi": 2.2973,
        "status": "critical",
        "thresholds": {
            "warning": 0.10,
            "critical": 0.25,
        },
        "note": "Retrospective drift evaluation.",
    }

    monkeypatch.setattr(
        monitoring_endpoint.DemandDriftMonitor,
        "evaluate",
        lambda self: expected,
    )

    with TestClient(app, headers=admin_headers) as client:
        response = client.get("/api/v1/monitoring/drift")

    assert response.status_code == 200
    assert response.json() == expected


def test_performance_monitoring_handles_missing_artifact(monkeypatch, admin_headers):
    def raise_missing_file(self):
        raise FileNotFoundError("Prediction artifact not found.")

    monkeypatch.setattr(
        monitoring_endpoint.PerformanceMonitor,
        "evaluate",
        raise_missing_file,
    )

    with TestClient(app, headers=admin_headers) as client:
        response = client.get("/api/v1/monitoring/performance")

    assert response.status_code == 503
    assert "Prediction artifact not found." in response.json()["detail"]


def test_demand_drift_handles_missing_artifact(monkeypatch, admin_headers):
    def raise_missing_file(self):
        raise FileNotFoundError("Demand history not found.")

    monkeypatch.setattr(
        monitoring_endpoint.DemandDriftMonitor,
        "evaluate",
        raise_missing_file,
    )

    with TestClient(app, headers=admin_headers) as client:
        response = client.get("/api/v1/monitoring/drift")

    assert response.status_code == 503
    assert "Demand history not found." in response.json()["detail"]

def test_performance_endpoint_accepts_null_percentage_metrics(
    monkeypatch,
    admin_headers,
):
    expected = {
        "model": "LinearRegression",
        "evaluation_source": "Saved chronological test predictions",
        "observations": 3,
        "mae": 0.0,
        "rmse": 0.0,
        "r2": 1.0,
        "mape_pct": None,
        "wape_pct": None,
        "prediction_bias": 0.0,
        "actual_mean": 0.0,
        "predicted_mean": 0.0,
        "status": "baseline_recorded",
        "note": "All actual demand values are zero.",
    }

    monkeypatch.setattr(
        monitoring_endpoint.PerformanceMonitor,
        "evaluate",
        lambda self: expected,
    )

    with TestClient(app, headers=admin_headers) as client:
        response = client.get("/api/v1/monitoring/performance")

    assert response.status_code == 200, response.text
    assert response.json()["mape_pct"] is None
    assert response.json()["wape_pct"] is None
