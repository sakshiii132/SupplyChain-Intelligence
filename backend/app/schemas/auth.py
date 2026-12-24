from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.user import AccountApprovalStatus, UserRole


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    requested_role: UserRole = UserRole.ANALYST


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: UserRole
    requested_role: UserRole
    approval_status: AccountApprovalStatus
    is_active: bool
    is_super_admin: bool


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
