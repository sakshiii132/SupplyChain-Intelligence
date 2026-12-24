from app.schemas.decision_intelligence.scenario import (
    ScenarioMetrics,
    ScenarioRequest,
    ScenarioResponse,
)


class ScenarioService:
    """Run read-only what-if inventory simulations."""

    DATA_SOURCE = "User-defined hypothetical scenario"

    NOTE = (
        "Simulation uses simplified inventory assumptions. "
        "It does not modify live PostgreSQL inventory or purchase orders."
    )

    @staticmethod
    def _calculate_metrics(
        average_daily_demand: float,
        current_inventory: int,
        lead_time_days: int,
        safety_stock: float,
    ) -> ScenarioMetrics:

        reorder_point = (
            average_daily_demand * lead_time_days
            + safety_stock
        )

        days_of_inventory = (
            current_inventory / average_daily_demand
            if average_daily_demand > 0
            else 0.0
        )

        inventory_position = (
            "stockout"
            if current_inventory == 0
            else "below_reorder_point"
            if current_inventory <= reorder_point
            else "sufficient"
        )

        return ScenarioMetrics(
            average_daily_demand=round(average_daily_demand, 2),
            current_inventory=current_inventory,
            lead_time_days=lead_time_days,
            reorder_point=round(reorder_point, 2),
            days_of_inventory=round(days_of_inventory, 2),
            inventory_position=inventory_position,
        )

    @staticmethod
    def simulate(request: ScenarioRequest) -> ScenarioResponse:

        baseline = request.baseline
        changes = request.changes

        adjusted_demand = (
            baseline.average_daily_demand
            * (1 + changes.demand_change_percentage / 100)
        )

        adjusted_lead_time = (
            baseline.lead_time_days
            + changes.lead_time_change_days
        )

        adjusted_inventory = (
            baseline.current_inventory
            + changes.inventory_change_units
        )

        if adjusted_lead_time <= 0:
            raise ValueError(
                "Simulated lead time must be greater than zero."
            )

        if adjusted_inventory < 0:
            raise ValueError(
                "Simulated inventory cannot be negative."
            )

        baseline_metrics = ScenarioService._calculate_metrics(
            baseline.average_daily_demand,
            baseline.current_inventory,
            baseline.lead_time_days,
            baseline.safety_stock,
        )

        simulated_metrics = ScenarioService._calculate_metrics(
            adjusted_demand,
            adjusted_inventory,
            adjusted_lead_time,
            baseline.safety_stock,
        )

        return ScenarioResponse(
            scenario_name=request.scenario_name,
            baseline=baseline_metrics,
            simulated=simulated_metrics,
            changes_applied=changes,
            inventory_change=(
                adjusted_inventory - baseline.current_inventory
            ),
            days_of_inventory_change=round(
                simulated_metrics.days_of_inventory
                - baseline_metrics.days_of_inventory,
                2,
            ),
            data_source=ScenarioService.DATA_SOURCE,
            note=ScenarioService.NOTE,
        )
