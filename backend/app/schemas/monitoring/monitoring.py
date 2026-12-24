from pydantic import BaseModel


class PerformanceMonitoringResponse(BaseModel):
    model: str
    evaluation_source: str
    observations: int
    mae: float
    rmse: float
    r2: float
    mape_pct: float | None
    wape_pct: float | None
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


class DispatchPerformanceMonitoringResponse(BaseModel):
    model_name: str
    evaluation_source: str
    observations: int
    classification_threshold: float
    accuracy: float
    balanced_accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: float
    pr_auc: float
    actual_late_rate_pct: float
    predicted_late_rate_pct: float
    true_negatives: int
    false_positives: int
    false_negatives: int
    true_positives: int
    status: str
    note: str
