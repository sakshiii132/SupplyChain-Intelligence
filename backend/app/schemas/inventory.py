from datetime import datetime
from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


class InventoryCreate(BaseModel):
    product_id: int = Field(gt=0)
    warehouse_id: int = Field(gt=0)

    quantity_on_hand: int = Field(default=0, ge=0)
    reserved_quantity: int = Field(default=0, ge=0)
    unit_cost: Decimal | None = Field(
        default=None, ge=0, max_digits=12, decimal_places=2
    )
    reorder_point: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def validate_reserved_quantity(self):
        if self.reserved_quantity > self.quantity_on_hand:
            raise ValueError(
                "Reserved quantity cannot exceed quantity on hand"
            )
        return self


class InventoryUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    unit_cost: Decimal | None = Field(
        default=None, ge=0, max_digits=12, decimal_places=2
    )
    reorder_point: int | None = Field(default=None, ge=0)


class InventoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    warehouse_id: int
    quantity_on_hand: int
    reserved_quantity: int
    unit_cost: Decimal | None
    reorder_point: int
    updated_at: datetime
