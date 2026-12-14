from app.db.database import SessionLocal
from app.db.models import User, UserRole
from app.core.security import hash_password
from app.core.encryption import encrypt
from app.core.config import settings


def main() -> None:
    admin_email = settings.ADMIN_EMAIL.strip()
    admin_password = settings.ADMIN_PASSWORD

    if not admin_email or not admin_password:
        raise SystemExit(
            "Set ADMIN_EMAIL and ADMIN_PASSWORD in the environment before seeding an admin."
        )

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == admin_email).first()
        if user:
            print("Configured admin already exists.")
            return

        admin = User(
            email=admin_email,
            name_encrypted=encrypt("Admin User"),
            hashed_password=hash_password(admin_password),
            role=UserRole.admin,
            is_active=True,
        )
        db.add(admin)
        db.commit()
        print("Admin created from environment configuration.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
