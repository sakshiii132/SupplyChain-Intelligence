
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProductCreate(BaseModel):
    sku: str = Field(min_length=1, max_length=100)
    name: str = Field(min_length=1, max_length=255)
    category: str | None = Field(default=None, max_length=100)
    unit_of_measure: str = Field(default="unit", min_length=1, max_length=30)
    is_active: bool = True

    @field_validator("sku", "name", "unit_of_measure", mode="before")
    @classmethod
    def strip_required_strings(cls, value):
        if not isinstance(value, str):
            raise ValueError("Value must be a non-empty string")

        value = value.strip()

        if not value:
            raise ValueError("Value cannot be empty or whitespace")

        return value

    @field_validator("category", mode="before")
    @classmethod
    def normalize_category(cls, value):
        if value is None:
            return None

        if not isinstance(value, str):
            raise ValueError("Category must be a string")

        value = value.strip()
        return value if value else None


class ProductUpdate(BaseModel):
    sku: str | None = Field(default=None, min_length=1, max_length=100)
    name: str | None = Field(default=None, min_length=1, max_length=255)
    category: str | None = Field(default=None, max_length=100)
    unit_of_measure: str | None = Field(
        default=None, min_length=1, max_length=30
    )
    is_active: bool | None = None

    @field_validator("sku", "name", "unit_of_measure", mode="before")
    @classmethod
    def validate_optional_strings(cls, value):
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

    @field_validator("category", mode="before")
    @classmethod
    def normalize_category(cls, value):
        if value is None:
            return None

        if not isinstance(value, str):
            raise ValueError("Category must be a string")

        value = value.strip()
        return value if value else None


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sku: str
    name: str
    category: str | None
    unit_of_measure: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
