from app.schemas.decision_intelligence.comparison import (
    ScenarioComparisonRequest,
)
from app.schemas.decision_intelligence.scenario import (
    ScenarioRequest,
)
from app.services.decision_intelligence.comparison_service import (
    ScenarioComparisonService,
)
from app.services.decision_intelligence.scenario_service import (
    ScenarioService,
)


def create_scenario(name, inventory_change=0, demand_change=0):
    request = ScenarioRequest(
        scenario_name=name,
        baseline={
            "average_daily_demand": 10,
            "current_inventory": 100,
            "lead_time_days": 5,
            "safety_stock": 20,
        },
        changes={
            "inventory_change_units": inventory_change,
            "demand_change_percentage": demand_change,
        },
    )

    return ScenarioService.simulate(request)


def test_compare_two_scenarios():
    scenarios = [
        create_scenario("Baseline"),
        create_scenario("Higher inventory", inventory_change=100),
    ]

    request = ScenarioComparisonRequest(scenarios=scenarios)
    result = ScenarioComparisonService.compare(request)

    assert result.scenarios_compared == 2
    assert len(result.results) == 2
    assert result.best_scenario == "Higher inventory"


def test_sufficient_inventory_ranks_above_below_reorder_point():
    scenarios = [
        create_scenario("Low inventory", inventory_change=-50),
        create_scenario("Sufficient inventory", inventory_change=100),
    ]

    result = ScenarioComparisonService.compare(
        ScenarioComparisonRequest(scenarios=scenarios)
    )

    assert result.best_scenario == "Sufficient inventory"


def test_comparison_returns_recommendation_and_note():
    scenarios = [
        create_scenario("Scenario A"),
        create_scenario("Scenario B", inventory_change=50),
    ]

    result = ScenarioComparisonService.compare(
        ScenarioComparisonRequest(scenarios=scenarios)
    )

    assert "Scenario B" in result.recommendation
    assert "hypothetical" in result.comparison_note


def test_comparison_rejects_fewer_than_two_scenarios():
    scenario = create_scenario("Only scenario")

    try:
        ScenarioComparisonRequest(scenarios=[scenario])
        raise AssertionError("Expected validation error")
    except ValueError:
        pass
