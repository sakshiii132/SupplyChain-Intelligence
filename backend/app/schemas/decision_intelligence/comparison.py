from app.schemas.decision_intelligence.scenario import ScenarioResponse
from pydantic import BaseModel, ConfigDict, Field


class ScenarioComparisonRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenarios: list[ScenarioResponse] = Field(
        min_length=2,
        max_length=20,
    )


class ScenarioComparisonResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario_name: str
    reorder_point: float
    days_of_inventory: float
    current_inventory: int
    inventory_position: str
    inventory_change: int


class ScenarioComparisonResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenarios_compared: int
    results: list[ScenarioComparisonResult]
    best_scenario: str
    recommendation: str
    comparison_note: str
