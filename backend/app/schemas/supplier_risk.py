from pydantic import BaseModel, ConfigDict


class SupplierRiskFactors(BaseModel):
    model_config = ConfigDict(extra="forbid")

    late_delivery_penalty: float | None
    fulfilment_shortfall_penalty: float | None
    delay_severity_penalty: float | None
    outstanding_orders_penalty: float | None


class SupplierRiskResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    risk_score: float | None
    risk_level: str
    confidence: str
    completed_deliveries: int
    risk_factors: SupplierRiskFactors
    message: str
