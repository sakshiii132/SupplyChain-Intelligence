from pydantic import BaseModel, ConfigDict, Field


class ScenarioBaseline(BaseModel):
    model_config = ConfigDict(extra="forbid")

    average_daily_demand: float = Field(gt=0)
    current_inventory: int = Field(ge=0)
    lead_time_days: int = Field(gt=0)
    safety_stock: float = Field(ge=0)


class ScenarioChanges(BaseModel):
    model_config = ConfigDict(extra="forbid")

    demand_change_percentage: float = Field(
        default=0,
        ge=-90,
        le=500,
    )
    lead_time_change_days: int = Field(
        default=0,
        ge=-365,
        le=365,
    )
    inventory_change_units: int = Field(
        default=0,
        ge=-1000000,
        le=1000000,
    )


class ScenarioRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario_name: str = Field(min_length=1, max_length=100)
    baseline: ScenarioBaseline
    changes: ScenarioChanges = Field(default_factory=ScenarioChanges)


class ScenarioMetrics(BaseModel):
    model_config = ConfigDict(extra="forbid")

    average_daily_demand: float = Field(ge=0)
    current_inventory: int = Field(ge=0)
    lead_time_days: int = Field(gt=0)
    reorder_point: float = Field(ge=0)
    days_of_inventory: float = Field(ge=0)
    inventory_position: str


class ScenarioResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario_name: str
    baseline: ScenarioMetrics
    simulated: ScenarioMetrics
    changes_applied: ScenarioChanges
    inventory_change: int
    days_of_inventory_change: float
    data_source: str
    note: str
