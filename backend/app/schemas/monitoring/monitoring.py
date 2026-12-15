from pydantic import BaseModel, Field


class PerformanceMonitoringResponse(BaseModel):
    model: str
    evaluation_source: str
    observations: int
    mae: float
    rmse: float
    r2: float
    mape_pct: float
    wape_pct: float
    prediction_bias: float
    actual_mean: float
    predicted_mean: float
    status: str
    note: str


class DemandDriftResponse(BaseModel):
    metric: str
    reference_observations: int
    current_observations: int
    reference_mean: float
    current_mean: float
    mean_shift_pct: float | None
    reference_std: float
    current_std: float
    psi: float
    status: str
    thresholds: dict[str, float]
    note: str
