from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.auth import require_role, require_super_admin
from app.core.database import get_db
from app.models.user import AccountApprovalStatus, User, UserRole
from app.schemas.users import AdminUserResponse, ApprovalDecision, UserUpdate

router = APIRouter(prefix="/users", tags=["User Management"])


@router.get("/", response_model=list[AdminUserResponse])
def list_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN)),
):
    return db.scalars(select(User).order_by(User.id)).all()


@router.get("/pending", response_model=list[AdminUserResponse])
def list_pending_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_super_admin),
):
    return db.scalars(
        select(User)
        .where(User.approval_status == AccountApprovalStatus.PENDING)
        .order_by(User.created_at, User.id)
    ).all()


@router.post("/{user_id}/approval", response_model=AdminUserResponse)
def decide_user_approval(
    user_id: int,
    decision: ApprovalDecision,
    db: Session = Depends(get_db),
    _: User = Depends(require_super_admin),
):
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    if user.approval_status != AccountApprovalStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Only pending accounts can be approved or rejected.",
        )

    if decision.action == "approve":
        user.role = user.requested_role
        user.approval_status = AccountApprovalStatus.APPROVED
        user.is_active = True
    else:
        user.approval_status = AccountApprovalStatus.REJECTED

    db.commit()
    db.refresh(user)
    return user


@router.patch("/{user_id}", response_model=AdminUserResponse)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN)),
):
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    updates = user_data.model_dump(exclude_unset=True)

    if current_user.id == user_id and updates.get("is_active") is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot deactivate your own account.",
        )

    resulting_role = updates.get("role", user.role)
    resulting_active = updates.get("is_active", user.is_active)

    if user.is_super_admin and (
        resulting_role != UserRole.ADMIN or not resulting_active
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The main administrator cannot be demoted or deactivated.",
        )

    if user.role == UserRole.ADMIN and user.is_active:
        loses_admin_access = (
            resulting_role != UserRole.ADMIN or not resulting_active
        )

        if loses_admin_access:
            other_active_admin = db.scalar(
                select(User.id)
                .where(
                    User.role == UserRole.ADMIN,
                    User.is_active.is_(True),
                    User.id != user_id,
                )
                .limit(1)
            )

            if other_active_admin is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="The last active administrator cannot be demoted or deactivated.",
                )

    for field, value in updates.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)

    return user
