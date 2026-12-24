import joblib
import pytest
from app.ml.explainability import prediction_explainer
from app.ml.explainability.demand_explainer import DemandExplainer
from sklearn.linear_model import LinearRegression


def create_model_artifacts(tmp_path):
    features = ["lag_demand", "weekday"]

    X = [
        [0, 0],
        [1, 0],
        [0, 1],
        [1, 1],
    ]
    y = [2, 5, 1, 4]

    model = LinearRegression()
    model.fit(X, y)

    joblib.dump(
        model,
        tmp_path / "demand_forecasting_model.joblib",
    )
    joblib.dump(
        features,
        tmp_path / "demand_forecasting_features.joblib",
    )

    return model, features


def test_demand_explainer_returns_ranked_feature_importance(tmp_path):
    create_model_artifacts(tmp_path)

    explainer = DemandExplainer(artifact_dir=tmp_path)
    importance = explainer.get_feature_importance()

    assert len(importance) == 2
    assert importance.iloc[0]["importance_rank"] == 1
    assert importance.iloc[0]["feature"] == "lag_demand"
    assert importance.iloc[0]["direction"] == "increases prediction"


def test_demand_explainer_returns_model_summary(tmp_path):
    create_model_artifacts(tmp_path)

    summary = DemandExplainer(
        artifact_dir=tmp_path
    ).get_model_summary()

    assert summary["model_type"] == "LinearRegression"
    assert summary["feature_count"] == 2
    assert len(summary["top_features"]) == 2
    assert "does not establish causal influence" in summary["limitations"]


def test_demand_explainer_rejects_missing_model_artifact(tmp_path):
    with pytest.raises(FileNotFoundError, match="Model artifact"):
        DemandExplainer(artifact_dir=tmp_path)


def test_prediction_explainer_reconstructs_prediction(
    tmp_path,
    monkeypatch,
):
    create_model_artifacts(tmp_path)

    demand_explainer = DemandExplainer(artifact_dir=tmp_path)

    monkeypatch.setattr(
        prediction_explainer,
        "DemandExplainer",
        lambda: demand_explainer,
    )

    explainer = prediction_explainer.PredictionExplainer()

    result = explainer.explain({
        "lag_demand": 2,
        "weekday": 3,
    })

    assert result["predicted_demand"] == pytest.approx(5.0)
    assert result["reconstructed_prediction"] == pytest.approx(5.0)
    assert result["reconstruction_error"] < 1e-8
    assert len(result["contributions"]) == 2


def test_prediction_explainer_orders_contributions_by_magnitude(
    tmp_path,
    monkeypatch,
):
    create_model_artifacts(tmp_path)

    demand_explainer = DemandExplainer(artifact_dir=tmp_path)

    monkeypatch.setattr(
        prediction_explainer,
        "DemandExplainer",
        lambda: demand_explainer,
    )

    result = prediction_explainer.PredictionExplainer().explain({
        "lag_demand": 2,
        "weekday": 3,
    })

    contributions = result["contributions"]

    assert abs(contributions[0]["contribution"]) >= abs(
        contributions[1]["contribution"]
    )


def test_prediction_explainer_rejects_missing_features(
    tmp_path,
    monkeypatch,
):
    create_model_artifacts(tmp_path)

    demand_explainer = DemandExplainer(artifact_dir=tmp_path)

    monkeypatch.setattr(
        prediction_explainer,
        "DemandExplainer",
        lambda: demand_explainer,
    )

    explainer = prediction_explainer.PredictionExplainer()

    with pytest.raises(ValueError, match="Missing required features"):
        explainer.explain({"lag_demand": 2})
