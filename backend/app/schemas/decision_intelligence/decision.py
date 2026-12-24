from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class DecisionEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metric: str = Field(min_length=1, max_length=100)
    observed_value: float | str | None = None
    threshold: float | str | None = None
    explanation: str = Field(min_length=1, max_length=500)


class DecisionRecommendation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision_id: str = Field(min_length=1, max_length=100)
    category: Literal[
        "supplier_risk",
        "inventory_risk",
        "demand_risk",
        "replenishment",
    ]
    priority: Literal["critical", "high", "medium", "low"]

    title: str = Field(min_length=1, max_length=200)
    explanation: str = Field(min_length=1, max_length=1000)
    recommended_action: str = Field(min_length=1, max_length=1000)

    evidence: list[DecisionEvidence] = Field(default_factory=list)
    entity_type: str = Field(min_length=1, max_length=50)
    entity_id: int | str

    data_source: str = Field(min_length=1, max_length=200)
    limitations: list[str] = Field(default_factory=list)


class DecisionIntelligenceResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_recommendations: int = Field(ge=0)
    critical_count: int = Field(ge=0)
    high_count: int = Field(ge=0)
    medium_count: int = Field(ge=0)
    low_count: int = Field(ge=0)

    recommendations: list[DecisionRecommendation]
    generated_by: str
    data_note: str
