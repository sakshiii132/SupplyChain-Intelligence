from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_serializer, field_validator


class SupplierCreate(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=255)
    contact_email: str | None = Field(default=None, max_length=255)
    contact_phone: str | None = Field(default=None, max_length=30)
    country: str | None = Field(default=None, max_length=100)
    lead_time_days: Decimal | None = Field(default=None, ge=0, max_digits=6, decimal_places=2)
    reliability_score: Decimal | None = Field(
        default=None, ge=0, le=100, max_digits=5, decimal_places=2
    )
    is_active: bool = True

    @field_validator("code", "name", mode="before")
    @classmethod
    def validate_required_strings(cls, value):
        if not isinstance(value, str):
            raise ValueError("Value must be a non-empty string")

        value = value.strip()

        if not value:
            raise ValueError("Value cannot be empty or whitespace")

        return value

    @field_validator("contact_email", "contact_phone", "country", mode="before")
    @classmethod
    def normalize_optional_strings(cls, value):
        if value is None:
            return None

        if not isinstance(value, str):
            raise ValueError("Value must be a string")

        value = value.strip()
        return value if value else None


class SupplierUpdate(BaseModel):
    code: str | None = Field(default=None, min_length=1, max_length=50)
    name: str | None = Field(default=None, min_length=1, max_length=255)
    contact_email: str | None = Field(default=None, max_length=255)
    contact_phone: str | None = Field(default=None, max_length=30)
    country: str | None = Field(default=None, max_length=100)
    lead_time_days: Decimal | None = Field(default=None, ge=0, max_digits=6, decimal_places=2)
    reliability_score: Decimal | None = Field(
        default=None, ge=0, le=100, max_digits=5, decimal_places=2
    )
    is_active: bool | None = None

    @field_validator("code", "name", mode="before")
    @classmethod
    def validate_required_strings(cls, value):
        if not isinstance(value, str):
            raise ValueError("Value cannot be null and must be a string")

        value = value.strip()

        if not value:
            raise ValueError("Value cannot be empty or whitespace")

        return value

    @field_validator("is_active", mode="before")
    @classmethod
    def validate_is_active(cls, value):
        if value is None:
            raise ValueError("is_active cannot be null")

        return value

    @field_validator("contact_email", "contact_phone", "country", mode="before")
    @classmethod
    def normalize_optional_strings(cls, value):
        if value is None:
            return None

        if not isinstance(value, str):
            raise ValueError("Value must be a string")

        value = value.strip()
        return value if value else None


class SupplierResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    contact_email: str | None
    contact_phone: str | None
    country: str | None
    lead_time_days: Decimal | None
    reliability_score: Decimal | None
    is_active: bool
    created_at: datetime

    @field_serializer("lead_time_days", "reliability_score")
    def serialize_decimal_fields(self, value):
        return float(value) if value is not None else None
