from pydantic import BaseModel, ConfigDict, Field, field_validator


class DispatchDelayPredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_items: int = Field(gt=0)
    total_order_value: float = Field(ge=0, allow_inf_nan=False)
    total_freight_value: float = Field(ge=0, allow_inf_nan=False)
    average_item_price: float = Field(ge=0, allow_inf_nan=False)

    seller_state: str = Field(min_length=1, max_length=100)
    seller_city: str = Field(min_length=1, max_length=150)

    purchase_weekday: int = Field(ge=0, le=6)
    purchase_month: int = Field(ge=1, le=12)
    purchase_hour: int = Field(ge=0, le=23)

    deadline_gap_days: float = Field(allow_inf_nan=False)
    historical_order_count: int = Field(ge=0)
    historical_late_rate: float = Field(
        ge=0, le=1, allow_inf_nan=False
    )
    historical_average_delay: float = Field(allow_inf_nan=False)

    @field_validator("seller_state", "seller_city", mode="before")
    @classmethod
    def validate_location_strings(cls, value):
        if not isinstance(value, str):
            raise ValueError("Location must be a string")

        value = value.strip()

        if not value:
            raise ValueError("Location cannot be empty")

        return value


class DispatchDelayPredictionResponse(BaseModel):
    predicted_dispatch_late: bool
    late_probability: float
    classification_threshold: float
    risk_level: str
    model_name: str
    model_task: str
    prediction_note: str
