from uuid import uuid4

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.main import app
from app.models.user import AccountApprovalStatus, User, UserRole
from fastapi.testclient import TestClient

client = TestClient(app)


def create_test_user(
    role=UserRole.ANALYST,
    requested_role=UserRole.ANALYST,
    approval_status=AccountApprovalStatus.APPROVED,
):
    email = f"users-api-{uuid4().hex}@example.com"
    db = SessionLocal()

    try:
        user = User(
            email=email,
            hashed_password=hash_password("TestPassword123!"),
            role=role,
            requested_role=requested_role,
            approval_status=approval_status,
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user.id, email
    finally:
        db.close()


def cleanup_test_user(email):
    db = SessionLocal()
    try:
        db.query(User).filter(User.email == email).delete()
        db.commit()
    finally:
        db.close()


def test_admin_can_list_users(admin_headers):
    response = client.get("/api/v1/users/", headers=admin_headers)

    assert response.status_code == 200, response.text
    assert isinstance(response.json(), list)

    if response.json():
        user = response.json()[0]
        assert "id" in user
        assert "email" in user
        assert "role" in user
        assert "is_active" in user
        assert "created_at" in user
        assert "hashed_password" not in user


def test_analyst_cannot_list_users(analyst_headers):
    response = client.get("/api/v1/users/", headers=analyst_headers)

    assert response.status_code == 403


def test_admin_can_update_user_role_and_status(admin_headers):
    user_id, email = create_test_user()

    try:
        response = client.patch(
            f"/api/v1/users/{user_id}",
            headers=admin_headers,
            json={"role": "admin", "is_active": False},
        )

        assert response.status_code == 200, response.text
        data = response.json()
        assert data["id"] == user_id
        assert data["role"] == "admin"
        assert data["is_active"] is False
        assert "hashed_password" not in data
    finally:
        cleanup_test_user(email)


def test_admin_cannot_deactivate_own_account(admin_headers):
    profile = client.get("/api/v1/auth/me", headers=admin_headers)
    assert profile.status_code == 200, profile.text

    user_id = profile.json()["id"]

    response = client.patch(
        f"/api/v1/users/{user_id}",
        headers=admin_headers,
        json={"is_active": False},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "You cannot deactivate your own account."

def test_last_active_admin_cannot_be_demoted(admin_headers):
    profile = client.get("/api/v1/auth/me", headers=admin_headers)
    assert profile.status_code == 200, profile.text

    user_id = profile.json()["id"]

    response = client.patch(
        f"/api/v1/users/{user_id}",
        headers=admin_headers,
        json={"role": "analyst"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "The main administrator cannot be demoted or deactivated."
    )


def test_update_nonexistent_user_returns_404(admin_headers):
    response = client.patch(
        "/api/v1/users/999999999",
        headers=admin_headers,
        json={"is_active": False},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found."



def test_main_admin_can_list_pending_users(admin_headers):
    user_id, email = create_test_user(
        requested_role=UserRole.ADMIN,
        approval_status=AccountApprovalStatus.PENDING,
    )

    try:
        response = client.get(
            "/api/v1/users/pending",
            headers=admin_headers,
        )

        assert response.status_code == 200, response.text
        pending = response.json()
        user = next(item for item in pending if item["id"] == user_id)

        assert user["approval_status"] == "pending"
        assert user["requested_role"] == "admin"
        assert user["role"] == "analyst"
    finally:
        cleanup_test_user(email)


def test_main_admin_can_approve_requested_admin_account(admin_headers):
    user_id, email = create_test_user(
        requested_role=UserRole.ADMIN,
        approval_status=AccountApprovalStatus.PENDING,
    )

    try:
        response = client.post(
            f"/api/v1/users/{user_id}/approval",
            headers=admin_headers,
            json={"action": "approve"},
        )

        assert response.status_code == 200, response.text
        data = response.json()
        assert data["approval_status"] == "approved"
        assert data["role"] == "admin"
        assert data["requested_role"] == "admin"
        assert data["is_active"] is True
    finally:
        cleanup_test_user(email)


def test_main_admin_can_reject_pending_account(admin_headers):
    user_id, email = create_test_user(
        approval_status=AccountApprovalStatus.PENDING,
    )

    try:
        response = client.post(
            f"/api/v1/users/{user_id}/approval",
            headers=admin_headers,
            json={"action": "reject"},
        )

        assert response.status_code == 200, response.text
        assert response.json()["approval_status"] == "rejected"
        assert response.json()["role"] == "analyst"
    finally:
        cleanup_test_user(email)


def test_ordinary_admin_cannot_list_pending_users(ordinary_admin_headers):
    response = client.get(
        "/api/v1/users/pending",
        headers=ordinary_admin_headers,
    )

    assert response.status_code == 403


def test_ordinary_admin_cannot_approve_pending_user(ordinary_admin_headers):
    user_id, email = create_test_user(
        approval_status=AccountApprovalStatus.PENDING,
    )

    try:
        response = client.post(
            f"/api/v1/users/{user_id}/approval",
            headers=ordinary_admin_headers,
            json={"action": "approve"},
        )

        assert response.status_code == 403
    finally:
        cleanup_test_user(email)


def test_cannot_approve_account_that_is_not_pending(admin_headers):
    user_id, email = create_test_user()

    try:
        response = client.post(
            f"/api/v1/users/{user_id}/approval",
            headers=admin_headers,
            json={"action": "approve"},
        )

        assert response.status_code == 409
    finally:
        cleanup_test_user(email)
