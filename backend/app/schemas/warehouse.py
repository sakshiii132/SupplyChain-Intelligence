
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class WarehouseCreate(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=255)
    address: str | None = Field(default=None, max_length=500)
    city: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    country: str | None = Field(default=None, max_length=100)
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

    @field_validator("address", "city", "state", "country", mode="before")
    @classmethod
    def normalize_optional_strings(cls, value):
        if value is None:
            return None
        if not isinstance(value, str):
            raise ValueError("Value must be a string")
        value = value.strip()
        return value if value else None


class WarehouseUpdate(BaseModel):
    code: str | None = Field(default=None, min_length=1, max_length=50)
    name: str | None = Field(default=None, min_length=1, max_length=255)
    address: str | None = Field(default=None, max_length=500)
    city: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    country: str | None = Field(default=None, max_length=100)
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

    @field_validator("address", "city", "state", "country", mode="before")
    @classmethod
    def normalize_optional_strings(cls, value):
        if value is None:
            return None
        if not isinstance(value, str):
            raise ValueError("Value must be a string")
        value = value.strip()
        return value if value else None


class WarehouseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    address: str | None
    city: str | None
    state: str | None
    country: str | None
    is_active: bool
    created_at: datetime
