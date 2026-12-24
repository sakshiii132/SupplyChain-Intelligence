from app.api.v1.endpoints import monitoring as monitoring_endpoint
from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

BASE_URL = "/api/v1/monitoring/dispatch-performance"


def test_analyst_can_get_dispatch_performance_metrics(analyst_headers):
    response = client.get(BASE_URL, headers=analyst_headers)

    assert response.status_code == 200, response.text

    data = response.json()

    assert data["model_name"] == "Random Forest"
    assert data["observations"] == 19246
    assert data["classification_threshold"] == 0.55
    assert data["accuracy"] == 0.8173
    assert data["precision"] == 0.1873
    assert data["recall"] == 0.3547
    assert data["f1_score"] == 0.2451
    assert data["roc_auc"] == 0.6548
    assert data["pr_auc"] == 0.1608

    assert data["status"] == "baseline_recorded"
    assert data["true_positives"] == 571


def test_dispatch_performance_rejects_missing_authentication():
    response = client.get(BASE_URL)

    assert response.status_code == 401


def test_dispatch_performance_handles_missing_artifact(
    monkeypatch,
    analyst_headers,
):
    def raise_missing_file(self):
        raise FileNotFoundError("Dispatch predictions not found.")

    monkeypatch.setattr(
        monitoring_endpoint.DispatchPerformanceMonitor,
        "evaluate",
        raise_missing_file,
    )

    response = client.get(BASE_URL, headers=analyst_headers)

    assert response.status_code == 503
    assert "Dispatch predictions not found." in response.json()["detail"]
