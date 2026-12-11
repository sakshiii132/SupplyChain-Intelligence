from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class StockMovementRequest(BaseModel):
    quantity: int = Field(gt=0)
    reference_number: str | None = Field(
        default=None,
        max_length=100,
    )
    notes: str | None = Field(
        default=None,
        max_length=2000,
    )


class InventoryMovementResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    inventory_id: int
    movement_type: str
    quantity_change: int
    reserved_change: int
    quantity_before: int
    quantity_after: int
    reserved_before: int
    reserved_after: int
    reference_number: str | None
    notes: str | None
    created_at: datetime
