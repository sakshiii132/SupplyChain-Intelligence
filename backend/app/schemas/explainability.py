from pydantic import BaseModel, ConfigDict, Field


class DemandPredictionExplanationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    day_of_week: int = Field(ge=0, le=6)
    day_of_month: int = Field(ge=1, le=31)
    month: int = Field(ge=1, le=12)
    day_of_year: int = Field(ge=1, le=366)
    is_weekend: int = Field(ge=0, le=1)

    lag_1: float = Field(ge=0)
    lag_7: float = Field(ge=0)
    lag_14: float = Field(ge=0)
    lag_28: float = Field(ge=0)

    rolling_mean_7: float = Field(ge=0)
    rolling_mean_14: float = Field(ge=0)
    rolling_mean_28: float = Field(ge=0)


class FeatureContribution(BaseModel):
    model_config = ConfigDict(extra="forbid")

    feature: str
    value: float
    coefficient: float
    contribution: float


class DemandPredictionExplanationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    predicted_demand: float
    intercept: float
    contributions: list[FeatureContribution]
    reconstructed_prediction: float
    reconstruction_error: float
    explanation_method: str


class FeatureImportance(BaseModel):
    model_config = ConfigDict(extra="forbid")

    importance_rank: int
    feature: str
    coefficient: float
    absolute_coefficient: float
    direction: str


class DemandModelExplanationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model_type: str
    feature_count: int
    intercept: float
    top_features: list[FeatureImportance]
    explanation_method: str
    limitations: str

class DispatchFeatureImportance(BaseModel):
    model_config = ConfigDict(extra="forbid")

    importance_rank: int
    feature: str
    importance: float
    encoded_feature_count: int


class DispatchModelExplanationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model_name: str
    model_task: str
    original_feature_count: int
    transformed_feature_count: int
    classification_threshold: float
    top_features: list[DispatchFeatureImportance]
    explanation_method: str
    limitations: str
