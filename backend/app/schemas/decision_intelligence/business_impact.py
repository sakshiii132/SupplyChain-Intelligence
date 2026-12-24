from decimal import Decimal

from app.schemas.decision_intelligence.scenario import ScenarioResponse
from pydantic import BaseModel, ConfigDict, Field


class BusinessImpactRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario: ScenarioResponse
    unit_cost: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    annual_carrying_cost_rate: float = Field(
        default=20.0,
        ge=0,
        le=100,
    )


class BusinessImpactResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario_name: str
    inventory_investment_change: Decimal
    annual_carrying_cost_change: Decimal
    inventory_coverage_change_days: float
    inventory_units_change: int
    financial_interpretation: str
    assumptions: list[str]
