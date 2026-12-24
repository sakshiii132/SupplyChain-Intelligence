import pytest
from app.ml.explainability.dispatch_explainer import DispatchExplainer


def test_dispatch_feature_importance_aggregates_original_features():
    explainer = DispatchExplainer()

    importance = explainer.get_feature_importance()

    assert len(importance) == 13
    assert set(importance["feature"]) == set(explainer.features)

    assert importance["importance_rank"].tolist() == list(range(1, 14))

    assert importance["importance"].sum() == pytest.approx(
        1.0,
        abs=1e-5,
    )


def test_dispatch_categorical_features_are_aggregated():
    explainer = DispatchExplainer()

    importance = explainer.get_feature_importance()

    seller_state = importance[
        importance["feature"] == "seller_state"
    ].iloc[0]

    seller_city = importance[
        importance["feature"] == "seller_city"
    ].iloc[0]

    assert seller_state["encoded_feature_count"] > 1
    assert seller_city["encoded_feature_count"] > 1


def test_dispatch_model_summary():
    explainer = DispatchExplainer()

    summary = explainer.get_model_summary()

    assert summary["model_name"] == "Random Forest"
    assert summary["model_task"] == "Supplier dispatch delay prediction"
    assert summary["original_feature_count"] == 13
    assert summary["transformed_feature_count"] == 499
    assert summary["classification_threshold"] == pytest.approx(0.55)
    assert len(summary["top_features"]) == 5


def test_dispatch_explanation_documents_limitations():
    summary = DispatchExplainer().get_model_summary()

    limitations = summary["limitations"].lower()

    assert "causality" in limitations
    assert "individual predictions" in limitations
