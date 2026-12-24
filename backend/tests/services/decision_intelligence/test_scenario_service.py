import pytest
from app.schemas.decision_intelligence.scenario import (
    ScenarioRequest,
)
from app.services.decision_intelligence.scenario_service import (
    ScenarioService,
)


def make_request(changes=None):
    return ScenarioRequest(
        scenario_name="Test scenario",
        baseline={
            "average_daily_demand": 10,
            "current_inventory": 100,
            "lead_time_days": 5,
            "safety_stock": 20,
        },
        changes=changes or {},
    )


def test_baseline_scenario_without_changes():
    result = ScenarioService.simulate(make_request())

    assert result.baseline.average_daily_demand == 10
    assert result.simulated.average_daily_demand == 10

    assert result.baseline.reorder_point == 70
    assert result.simulated.reorder_point == 70

    assert result.baseline.days_of_inventory == 10
    assert result.simulated.days_of_inventory == 10

    assert result.inventory_change == 0
    assert result.days_of_inventory_change == 0
    assert result.simulated.inventory_position == "sufficient"


def test_increased_demand_and_lead_time():
    result = ScenarioService.simulate(
        make_request(
            {
                "demand_change_percentage": 50,
                "lead_time_change_days": 3,
            }
        )
    )

    assert result.simulated.average_daily_demand == 15
    assert result.simulated.lead_time_days == 8
    assert result.simulated.reorder_point == 140

    assert result.baseline.reorder_point == 70
    assert result.simulated.days_of_inventory == 6.67


def test_increased_inventory():
    result = ScenarioService.simulate(
        make_request({"inventory_change_units": 50})
    )

    assert result.simulated.current_inventory == 150
    assert result.inventory_change == 50
    assert result.simulated.days_of_inventory == 15


def test_negative_simulated_inventory_is_rejected():
    request = make_request({"inventory_change_units": -150})

    with pytest.raises(
        ValueError,
        match="Simulated inventory cannot be negative",
    ):
        ScenarioService.simulate(request)


@pytest.mark.parametrize(
    "lead_time_change",
    [-5, -6],
)
def test_non_positive_simulated_lead_time_is_rejected(
    lead_time_change,
):
    request = make_request(
        {"lead_time_change_days": lead_time_change}
    )

    with pytest.raises(
        ValueError,
        match="Simulated lead time must be greater than zero",
    ):
        ScenarioService.simulate(request)
