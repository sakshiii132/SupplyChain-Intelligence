from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator

from app.models.user import AccountApprovalStatus, UserRole


class UserUpdate(BaseModel):
    role: UserRole | None = None
    is_active: bool | None = None

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")

        if self.role is None and "role" in self.model_fields_set:
            raise ValueError("Role cannot be null.")

        if self.is_active is None and "is_active" in self.model_fields_set:
            raise ValueError("Account status cannot be null.")

        return self


class ApprovalDecision(BaseModel):
    action: Literal["approve", "reject"]


class AdminUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: UserRole
    requested_role: UserRole
    approval_status: AccountApprovalStatus
    is_active: bool
    is_super_admin: bool
    created_at: datetime
