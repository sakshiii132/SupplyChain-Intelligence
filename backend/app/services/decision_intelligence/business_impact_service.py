from decimal import ROUND_HALF_UP, Decimal

from app.schemas.decision_intelligence.business_impact import (
    BusinessImpactRequest,
    BusinessImpactResponse,
)


class BusinessImpactService:
    """Estimate financial effects of a hypothetical inventory scenario."""

    ASSUMPTIONS = [
        "Inventory valuation uses the supplied unit cost.",
        "Annual carrying cost is calculated using the supplied percentage.",
        "Carrying cost is estimated as a percentage of inventory value.",
        "Lost sales, stockout penalties, taxes, and other operational costs are excluded.",
        "This analysis is hypothetical and does not modify live inventory.",
    ]

    @staticmethod
    def analyze(
        request: BusinessImpactRequest,
    ) -> BusinessImpactResponse:

        scenario = request.scenario

        unit_cost = request.unit_cost
        carrying_rate = (
            Decimal(str(request.annual_carrying_cost_rate))
            / Decimal("100")
        )

        inventory_investment_change = (
            Decimal(scenario.inventory_change) * unit_cost
        ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        annual_carrying_cost_change = (
            inventory_investment_change * carrying_rate
        ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        coverage_change = scenario.days_of_inventory_change

        if inventory_investment_change > 0:
            financial_interpretation = (
                f"Scenario '{scenario.scenario_name}' requires an "
                f"additional inventory investment of "
                f"{inventory_investment_change}."
            )
        elif inventory_investment_change < 0:
            financial_interpretation = (
                f"Scenario '{scenario.scenario_name}' releases "
                f"inventory capital worth "
                f"{abs(inventory_investment_change)}."
            )
        else:
            financial_interpretation = (
                f"Scenario '{scenario.scenario_name}' does not change "
                f"inventory investment."
            )

        if annual_carrying_cost_change > 0:
            financial_interpretation += (
                f" Estimated annual carrying cost increases by "
                f"{annual_carrying_cost_change}."
            )
        elif annual_carrying_cost_change < 0:
            financial_interpretation += (
                f" Estimated annual carrying cost decreases by "
                f"{abs(annual_carrying_cost_change)}."
            )

        return BusinessImpactResponse(
            scenario_name=scenario.scenario_name,
            inventory_investment_change=inventory_investment_change,
            annual_carrying_cost_change=annual_carrying_cost_change,
            inventory_coverage_change_days=coverage_change,
            inventory_units_change=scenario.inventory_change,
            financial_interpretation=financial_interpretation,
            assumptions=BusinessImpactService.ASSUMPTIONS,
        )
