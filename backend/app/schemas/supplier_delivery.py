from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

DeliveryStatus = Literal[
    "pending",
    "partially_received",
    "delivered",
    "cancelled",
]


class SupplierDeliveryCreate(BaseModel):
    purchase_order_number: str = Field(min_length=1, max_length=100)
    order_date: date
    expected_delivery_date: date
    actual_delivery_date: date | None = None
    quantity_ordered: int = Field(gt=0)
    quantity_received: int = Field(default=0, ge=0)
    status: DeliveryStatus = "pending"
    notes: str | None = Field(default=None, max_length=2000)

    @field_validator("purchase_order_number", mode="before")
    @classmethod
    def validate_purchase_order_number(cls, value):
        if not isinstance(value, str):
            raise ValueError("Purchase order number must be a string")

        value = value.strip()

        if not value:
            raise ValueError("Purchase order number cannot be empty")

        return value

    @field_validator("notes", mode="before")
    @classmethod
    def normalize_notes(cls, value):
        if value is None:
            return None

        if not isinstance(value, str):
            raise ValueError("Notes must be a string")

        value = value.strip()
        return value if value else None

    @model_validator(mode="after")
    def validate_delivery_data(self):
        if self.expected_delivery_date < self.order_date:
            raise ValueError("Expected delivery date cannot precede order date")

        if self.quantity_received > self.quantity_ordered:
            raise ValueError("Received quantity cannot exceed ordered quantity")

        if self.status == "pending":
            if self.quantity_received != 0 or self.actual_delivery_date is not None:
                raise ValueError(
                    "Pending deliveries must have zero received quantity "
                    "and no actual delivery date"
                )

        elif self.status == "partially_received":
            if not 0 < self.quantity_received < self.quantity_ordered:
                raise ValueError(
                    "Partially received deliveries must have a received "
                    "quantity between zero and the ordered quantity"
                )
            if self.actual_delivery_date is not None:
                raise ValueError(
                    "Actual delivery date must remain empty until fully delivered"
                )

        elif self.status == "delivered":
            if self.quantity_received != self.quantity_ordered:
                raise ValueError("Delivered records must have all quantities received")
            if self.actual_delivery_date is None:
                raise ValueError("Delivered records require an actual delivery date")

        elif self.status == "cancelled":
            if self.actual_delivery_date is not None:
                raise ValueError("Cancelled deliveries cannot have an actual delivery date")

        if (
            self.actual_delivery_date is not None
            and self.actual_delivery_date < self.order_date
        ):
            raise ValueError("Actual delivery date cannot precede order date")

        return self


class SupplierDeliveryUpdate(BaseModel):
    expected_delivery_date: date = None
    actual_delivery_date: date | None = None
    quantity_received: int = Field(default=None, ge=0)
    status: DeliveryStatus = None
    notes: str | None = Field(default=None, max_length=2000)

    @field_validator("notes", mode="before")
    @classmethod
    def normalize_notes(cls, value):
        if value is None:
            return None

        if not isinstance(value, str):
            raise ValueError("Notes must be a string")

        value = value.strip()
        return value if value else None


class SupplierDeliveryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    supplier_id: int
    purchase_order_number: str
    order_date: date
    expected_delivery_date: date
    actual_delivery_date: date | None
    quantity_ordered: int
    quantity_received: int
    status: DeliveryStatus
    notes: str | None
    created_at: datetime


