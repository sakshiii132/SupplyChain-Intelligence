from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class DemandForecastingRequest(BaseModel):
    """Request a multi-day aggregate demand forecast."""

    model_config = ConfigDict(extra="forbid")

    horizon_days: int = Field(
        default=14,
        ge=1,
        le=30,
        description="Number of future days to forecast.",
    )


class DailyDemandForecast(BaseModel):
    """Predicted demand for one calendar day."""

    date: date
    horizon_day: int = Field(ge=1, le=30)
    predicted_demand: float = Field(ge=0)
    predicted_demand_rounded: int = Field(ge=0)


class DemandForecastingResponse(BaseModel):
    """Multi-day demand forecasting response."""

    model_name: str
    model_task: str
    horizon_days: int = Field(ge=1, le=30)
    history_start_date: date
    history_end_date: date
    forecast: list[DailyDemandForecast]
    prediction_note: str
