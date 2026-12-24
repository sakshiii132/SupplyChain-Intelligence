import getpass
import sys
from pathlib import Path

BACKEND_PATH = str(Path(__file__).resolve().parents[1] / "backend")
sys.path.insert(0, BACKEND_PATH)

from app.core.database import SessionLocal  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.models.user import User, UserRole  # noqa: E402
from sqlalchemy import select  # noqa: E402


def create_admin():
    email = input("Admin email: ").strip().lower()
    password = getpass.getpass("Admin password: ")
    confirm_password = getpass.getpass("Confirm admin password: ")

    if password != confirm_password:
        print("Passwords do not match.")
        return 1

    if len(password) < 12 or len(password) > 128:
        print("Password must contain between 12 and 128 characters.")
        return 1

    db = SessionLocal()

    try:
        existing_admin = db.scalar(
            select(User.id).where(User.role == UserRole.ADMIN).limit(1)
        )

        if existing_admin is not None:
            print("An Admin account already exists. Bootstrap refused.")
            return 1

        existing_user = db.scalar(
            select(User.id).where(User.email == email)
        )

        if existing_user is not None:
            print("This email already belongs to an account. Bootstrap refused.")
            return 1

        admin = User(
            email=email,
            hashed_password=hash_password(password),
            role=UserRole.ADMIN,
            is_active=True,
        )

        db.add(admin)
        db.commit()

        print(f"Admin account created successfully for {email}.")
        return 0

    except Exception:
        db.rollback()
        print("Admin creation failed. Check database configuration.")
        return 1

    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(create_admin())
