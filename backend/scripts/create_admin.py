from getpass import getpass

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User, UserRole
from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy import select


def main():
    print("=== SupplyChain Intelligence: Admin Bootstrap ===")

    email = input("Admin email: ").strip().lower()

    try:
        email = str(TypeAdapter(EmailStr).validate_python(email))
    except ValidationError:
        print("Invalid email address.")
        return

    password = getpass("Admin password (minimum 12 characters): ")
    confirmation = getpass("Confirm password: ")

    if len(password) < 12 or len(password) > 128:
        print("Password must contain between 12 and 128 characters.")
        return

    if password != confirmation:
        print("Passwords do not match.")
        return

    db = SessionLocal()

    try:
        existing_admin = db.scalar(
            select(User).where(User.role == UserRole.ADMIN)
        )

        if existing_admin:
            print("An Admin account already exists. Bootstrap refused.")
            return

        existing_user = db.scalar(
            select(User).where(User.email == email)
        )

        if existing_user:
            print("An account with this email already exists.")
            return

        admin = User(
            email=email,
            hashed_password=hash_password(password),
            role=UserRole.ADMIN,
            is_active=True,
        )

        db.add(admin)
        db.commit()

        print(f"Admin account created successfully: {email}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
