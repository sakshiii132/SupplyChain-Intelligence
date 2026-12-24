from app.schemas.decision_intelligence.comparison import (
    ScenarioComparisonRequest,
    ScenarioComparisonResponse,
    ScenarioComparisonResult,
)


class ScenarioComparisonService:
    """Compare hypothetical inventory scenarios."""

    COMPARISON_NOTE = (
        "Scenarios are ranked using a simplified inventory coverage "
        "and stock-position assessment. Results are hypothetical "
        "and do not modify live inventory."
    )

    @staticmethod
    def compare(
        request: ScenarioComparisonRequest,
    ) -> ScenarioComparisonResponse:

        results = [
            ScenarioComparisonResult(
                scenario_name=scenario.scenario_name,
                reorder_point=scenario.simulated.reorder_point,
                days_of_inventory=scenario.simulated.days_of_inventory,
                current_inventory=scenario.simulated.current_inventory,
                inventory_position=scenario.simulated.inventory_position,
                inventory_change=scenario.inventory_change,
            )
            for scenario in request.scenarios
        ]

        def ranking_key(result):
            position_rank = {
                "sufficient": 0,
                "below_reorder_point": 1,
                "stockout": 2,
            }

            return (
                position_rank.get(result.inventory_position, 3),
                -result.days_of_inventory,
                result.reorder_point,
            )

        best = min(results, key=ranking_key)

        recommendation = (
            f"'{best.scenario_name}' has the strongest inventory "
            f"position among the scenarios compared, with "
            f"{best.days_of_inventory} days of inventory coverage "
            f"and a reorder point of {best.reorder_point}."
        )

        return ScenarioComparisonResponse(
            scenarios_compared=len(results),
            results=results,
            best_scenario=best.scenario_name,
            recommendation=recommendation,
            comparison_note=ScenarioComparisonService.COMPARISON_NOTE,
        )
