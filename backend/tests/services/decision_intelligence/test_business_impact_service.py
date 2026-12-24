from decimal import Decimal

from app.schemas.decision_intelligence.business_impact import (
    BusinessImpactRequest,
)
from app.schemas.decision_intelligence.scenario import ScenarioRequest
from app.services.decision_intelligence.business_impact_service import (
    BusinessImpactService,
)
from app.services.decision_intelligence.scenario_service import (
    ScenarioService,
)


def create_scenario(inventory_change=0):
    request = ScenarioRequest(
        scenario_name="Financial impact test",
        baseline={
            "average_daily_demand": 10,
            "current_inventory": 100,
            "lead_time_days": 5,
            "safety_stock": 20,
        },
        changes={
            "inventory_change_units": inventory_change,
        },
    )

    return ScenarioService.simulate(request)


def test_additional_inventory_increases_investment_and_carrying_cost():
    request = BusinessImpactRequest(
        scenario=create_scenario(50),
        unit_cost="100.00",
        annual_carrying_cost_rate=20,
    )

    result = BusinessImpactService.analyze(request)

    assert result.inventory_units_change == 50
    assert result.inventory_investment_change == Decimal("5000.00")
    assert result.annual_carrying_cost_change == Decimal("1000.00")
    assert result.inventory_coverage_change_days == 5


def test_inventory_reduction_releases_capital():
    request = BusinessImpactRequest(
        scenario=create_scenario(-20),
        unit_cost="100.00",
        annual_carrying_cost_rate=20,
    )

    result = BusinessImpactService.analyze(request)

    assert result.inventory_units_change == -20
    assert result.inventory_investment_change == Decimal("-2000.00")
    assert result.annual_carrying_cost_change == Decimal("-400.00")
    assert result.inventory_coverage_change_days == -2
    assert "releases inventory capital" in result.financial_interpretation


def test_no_inventory_change_has_zero_financial_impact():
    request = BusinessImpactRequest(
        scenario=create_scenario(0),
        unit_cost="75.50",
        annual_carrying_cost_rate=20,
    )

    result = BusinessImpactService.analyze(request)

    assert result.inventory_investment_change == Decimal("0.00")
    assert result.annual_carrying_cost_change == Decimal("0.00")
    assert result.inventory_coverage_change_days == 0
    assert "does not change inventory investment" in result.financial_interpretation


def test_business_impact_includes_assumptions():
    request = BusinessImpactRequest(
        scenario=create_scenario(10),
        unit_cost="25.00",
    )

    result = BusinessImpactService.analyze(request)

    assert result.scenario_name == "Financial impact test"
    assert len(result.assumptions) >= 4
    assert any(
        "hypothetical" in assumption
        for assumption in result.assumptions
    )
