from datetime import date
from unittest.mock import Mock

from app.services.decision_intelligence.decision_engine import DecisionEngine


def test_aggregate_demand_recommendation():
    predictor = Mock()
    predictor.forecast.return_value = {
        "model_name": "Linear Regression",
        "model_task": "Daily aggregate demand forecasting",
        "horizon_days": 2,
        "history_start_date": date(2016, 9, 4),
        "history_end_date": date(2018, 8, 24),
        "forecast": [
            {
                "date": date(2018, 8, 25),
                "horizon_day": 1,
                "predicted_demand": 100.0,
                "predicted_demand_rounded": 100,
            },
            {
                "date": date(2018, 8, 26),
                "horizon_day": 2,
                "predicted_demand": 120.0,
                "predicted_demand_rounded": 120,
            },
        ],
        "prediction_note": "Historical Olist demonstration data; not live.",
    }

    recommendations = DecisionEngine._aggregate_demand_recommendations(
        predictor
    )

    assert len(recommendations) == 1

    recommendation = recommendations[0]

    assert recommendation.category == "demand_risk"
    assert recommendation.priority == "medium"
    assert recommendation.entity_type == "system"
    assert recommendation.entity_id == "aggregate-demand"

    assert recommendation.evidence[0].observed_value == 220.0
    assert recommendation.evidence[1].observed_value == 110.0
    assert recommendation.evidence[2].observed_value == 2.0

    assert any(
        "not live" in limitation.lower()
        for limitation in recommendation.limitations
    )

    predictor.forecast.assert_called_once_with(horizon_days=14)
def test_empty_demand_forecast_returns_no_recommendation():
    predictor = Mock()
    predictor.forecast.return_value = {
        "forecast": [],
        "prediction_note": "No forecast available.",
    }

    recommendations = DecisionEngine._aggregate_demand_recommendations(
        predictor
    )

    assert recommendations == []
    predictor.forecast.assert_called_once_with(horizon_days=14)
def test_zero_demand_returns_no_recommendation():
    predictor = Mock()
    predictor.forecast.return_value = {
        "forecast": [
            {"predicted_demand": 0.0},
            {"predicted_demand": 0.0},
        ],
        "prediction_note": "Historical demonstration data.",
    }

    recommendations = DecisionEngine._aggregate_demand_recommendations(
        predictor
    )

    assert recommendations == []
def test_historical_replenishment_recommendation():
    predictor = Mock()
    predictor.get_recommendations.return_value = [
        {
            "product_id": "historical-product-001",
            "inventory_action": "increase_reorder_point",
            "avg_daily_demand": 10.0,
            "recommended_reorder_point": 25.0,
            "lost_sales": 5.0,
        }
    ]

    recommendations = DecisionEngine._historical_replenishment_recommendations(
        predictor
    )

    assert len(recommendations) == 1

    recommendation = recommendations[0]

    assert recommendation.category == "replenishment"
    assert recommendation.priority == "high"
    assert recommendation.entity_type == "historical_product"
    assert recommendation.entity_id == "historical-product-001"
    assert recommendation.data_source == "Historical Olist inventory simulation"

    assert any(
        "not linked to internal postgresql product ids" in item.lower()
        for item in recommendation.limitations
    )

    predictor.get_recommendations.assert_called_once_with(
        limit=500,
        offset=0,
    )



def test_historical_replenishment_skips_non_actionable_records():
    predictor = Mock()
    predictor.get_recommendations.return_value = [
        {
            "product_id": "product-no-action",
            "inventory_action": "no_action",
            "avg_daily_demand": 5.0,
            "recommended_reorder_point": 10.0,
            "lost_sales": 0.0,
        },
        {
            "product_id": "product-missing-action",
            "inventory_action": None,
            "avg_daily_demand": 0.0,
            "recommended_reorder_point": 0.0,
            "lost_sales": 0.0,
        },
    ]

    recommendations = DecisionEngine._historical_replenishment_recommendations(
        predictor
    )

    assert recommendations == []
    predictor.get_recommendations.assert_called_once_with(
        limit=500,
        offset=0,
    )

def test_generate_recommendations_sorts_priorities_and_counts(monkeypatch):
    from app.schemas.decision_intelligence.decision import (
        DecisionRecommendation,
    )

    def make_recommendation(priority, category, decision_id):
        return DecisionRecommendation(
            decision_id=decision_id,
            category=category,
            priority=priority,
            title=f"{priority} recommendation",
            explanation="Test recommendation explanation.",
            recommended_action="Review the situation.",
            entity_type="system",
            entity_id=decision_id,
            data_source="Unit test",
        )

    monkeypatch.setattr(
        DecisionEngine,
        "_supplier_recommendations",
        lambda db: [
            make_recommendation("medium", "supplier_risk", "medium-1"),
            make_recommendation("critical", "supplier_risk", "critical-1"),
        ],
    )

    monkeypatch.setattr(
        DecisionEngine,
        "_inventory_recommendations",
        lambda db: [
            make_recommendation("low", "inventory_risk", "low-1"),
            make_recommendation("high", "inventory_risk", "high-1"),
        ],
    )

    response = DecisionEngine.generate_recommendations(db=Mock())

    assert [
        item.priority for item in response.recommendations
    ] == ["critical", "high", "medium", "low"]

    assert response.total_recommendations == 4
    assert response.critical_count == 1
    assert response.high_count == 1
    assert response.medium_count == 1
    assert response.low_count == 1

    assert response.generated_by == DecisionEngine.GENERATED_BY


def test_generate_recommendations_sorts_by_category_and_id(monkeypatch):
    from app.schemas.decision_intelligence.decision import (
        DecisionRecommendation,
    )

    def make_recommendation(category, decision_id):
        return DecisionRecommendation(
            decision_id=decision_id,
            category=category,
            priority="high",
            title="High priority recommendation",
            explanation="Test explanation.",
            recommended_action="Review the situation.",
            entity_type="system",
            entity_id=decision_id,
            data_source="Unit test",
        )

    monkeypatch.setattr(
        DecisionEngine,
        "_supplier_recommendations",
        lambda db: [
            make_recommendation("supplier_risk", "supplier-z"),
            make_recommendation("supplier_risk", "supplier-a"),
        ],
    )

    monkeypatch.setattr(
        DecisionEngine,
        "_inventory_recommendations",
        lambda db: [
            make_recommendation("inventory_risk", "inventory-a"),
        ],
    )

    response = DecisionEngine.generate_recommendations(db=Mock())

    actual_order = [
        (item.category, item.decision_id)
        for item in response.recommendations
    ]

    assert actual_order == [
        ("inventory_risk", "inventory-a"),
        ("supplier_risk", "supplier-a"),
        ("supplier_risk", "supplier-z"),
    ]
