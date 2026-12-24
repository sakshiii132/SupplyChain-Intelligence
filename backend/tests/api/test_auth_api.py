from datetime import timedelta
from uuid import uuid4

import jwt
from app.core.config import get_settings
from app.core.database import SessionLocal
from app.core.rate_limit import limiter
from app.core.security import create_access_token
from app.main import app
from app.models.user import AccountApprovalStatus, User
from fastapi.testclient import TestClient

client = TestClient(app)


def create_unique_email():
    return f"auth-{uuid4().hex}@example.com"


def cleanup_user(email):
    db = SessionLocal()
    try:
        db.query(User).filter(User.email == email).delete()
        db.commit()
    finally:
        db.close()


def test_register_user_with_analyst_role():
    email = create_unique_email()
    password = "StrongPassword123!"

    try:
        response = client.post(
            "/api/v1/auth/register",
            json={"email": email, "password": password},
        )

        assert response.status_code == 201, response.text

        data = response.json()
        assert data["email"] == email
        assert data["role"] == "analyst"
        assert data["requested_role"] == "analyst"
        assert data["approval_status"] == "pending"
        assert data["is_active"] is True
        assert "hashed_password" not in data

        db = SessionLocal()
        try:
            user = db.query(User).filter(User.email == email).first()
            assert user is not None
            assert user.hashed_password != password
            assert user.hashed_password.startswith("$argon2")
        finally:
            db.close()

    finally:
        cleanup_user(email)


def test_duplicate_email_registration_rejected():
    email = create_unique_email()
    payload = {
        "email": email,
        "password": "StrongPassword123!",
    }

    try:
        first_response = client.post(
            "/api/v1/auth/register",
            json=payload,
        )
        assert first_response.status_code == 201

        duplicate_response = client.post(
            "/api/v1/auth/register",
            json=payload,
        )
        assert duplicate_response.status_code == 409

    finally:
        cleanup_user(email)


def test_login_returns_access_token_and_user_profile():
    email = create_unique_email()
    password = "StrongPassword123!"

    try:
        register_response = client.post(
            "/api/v1/auth/register",
            json={"email": email, "password": password},
        )
        assert register_response.status_code == 201

        db = SessionLocal()
        try:
            user = db.query(User).filter(User.email == email).first()
            assert user is not None
            user.role = user.requested_role
            user.approval_status = AccountApprovalStatus.APPROVED
            db.commit()
        finally:
            db.close()

        login_response = client.post(
            "/api/v1/auth/login",
            data={"username": email, "password": password},
        )

        assert login_response.status_code == 200, login_response.text

        token_data = login_response.json()
        assert token_data["access_token"]
        assert token_data["token_type"] == "bearer"
        assert token_data["user"]["email"] == email
        assert token_data["user"]["role"] == "analyst"

        profile_response = client.get(
            "/api/v1/auth/me",
            headers={
                "Authorization": f"Bearer {token_data['access_token']}"
            },
        )

        assert profile_response.status_code == 200
        assert profile_response.json()["email"] == email
        assert profile_response.json()["role"] == "analyst"

    finally:
        cleanup_user(email)




def test_pending_user_cannot_login():
    email = create_unique_email()
    password = "StrongPassword123!"

    try:
        register_response = client.post(
            "/api/v1/auth/register",
            json={"email": email, "password": password},
        )
        assert register_response.status_code == 201

        login_response = client.post(
            "/api/v1/auth/login",
            data={"username": email, "password": password},
        )

        assert login_response.status_code == 403
        assert login_response.json()["detail"] == (
            "Your account is awaiting administrator approval."
        )
    finally:
        cleanup_user(email)


def test_rejected_user_cannot_login():
    email = create_unique_email()
    password = "StrongPassword123!"

    try:
        register_response = client.post(
            "/api/v1/auth/register",
            json={"email": email, "password": password},
        )
        assert register_response.status_code == 201

        db = SessionLocal()
        try:
            user = db.query(User).filter(User.email == email).first()
            assert user is not None
            user.approval_status = AccountApprovalStatus.REJECTED
            db.commit()
        finally:
            db.close()

        login_response = client.post(
            "/api/v1/auth/login",
            data={"username": email, "password": password},
        )

        assert login_response.status_code == 403
        assert login_response.json()["detail"] == (
            "Your account registration was not approved."
        )
    finally:
        cleanup_user(email)

def test_login_rejects_invalid_password():
    email = create_unique_email()
    password = "StrongPassword123!"

    try:
        register_response = client.post(
            "/api/v1/auth/register",
            json={"email": email, "password": password},
        )
        assert register_response.status_code == 201

        response = client.post(
            "/api/v1/auth/login",
            data={
                "username": email,
                "password": "WrongPassword123!",
            },
        )

        assert response.status_code == 401
        assert response.json()["detail"] == "Invalid email or password."

    finally:
        cleanup_user(email)


def test_profile_rejects_missing_token():
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_profile_rejects_invalid_token():
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid.token.value"},
    )

    assert response.status_code == 401



def test_profile_rejects_malformed_user_id():
    token = create_access_token(subject="not-a-user-id")

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_profile_rejects_wrong_token_type():
    settings = get_settings()

    token = jwt.encode(
        {
            "sub": "1",
            "iat": 2000000000,
            "exp": 2100000000,
            "type": "refresh",
        },
        settings.secret_key,
        algorithm="HS256",
    )

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_profile_rejects_expired_token():
    token = create_access_token(
        subject="1",
        expires_delta=timedelta(seconds=-1),
    )

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401

def test_login_rate_limit_blocks_sixth_attempt():
    limiter.reset()

    try:
        responses = [
            client.post(
                "/api/v1/auth/login",
                data={
                    "username": "missing-user@example.com",
                    "password": "WrongPassword123!",
                },
            )
            for _ in range(6)
        ]

        assert all(
            response.status_code == 401
            for response in responses[:5]
        )
        assert responses[5].status_code == 429

    finally:
        limiter.reset()


def test_registration_rate_limit_blocks_eleventh_attempt():
    limiter.reset()
    email = create_unique_email()
    payload = {
        "email": email,
        "password": "StrongPassword123!",
    }

    try:
        responses = [
            client.post(
                "/api/v1/auth/register",
                json=payload,
            )
            for _ in range(11)
        ]

        assert responses[0].status_code == 201
        assert all(
            response.status_code == 409
            for response in responses[1:10]
        )
        assert responses[10].status_code == 429

    finally:
        cleanup_user(email)
        limiter.reset()
