from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import User
from app.core.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_otp,
)
from app.core.config import settings
from app.schemas.auth import LoginRequest, OTPVerifyRequest, RefreshRequest, TokenResponse
import redis
import smtplib
import logging
from email.mime.text import MIMEText

router = APIRouter()
logger = logging.getLogger(__name__)
redis_client = redis.Redis(host=settings.REDIS_HOST, port=6379, decode_responses=True)


def send_otp_email(to_email: str, otp: str) -> bool:
    """Send an OTP; expose it in logs only when explicit local demo mode is enabled."""
    try:
        msg = MIMEText(
            f"Your TalentAI verification code is: {otp}\n\nValid for 5 minutes."
        )
        msg["Subject"] = "TalentAI - Your OTP Code"
        msg["From"] = settings.SMTP_FROM
        msg["To"] = to_email
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASS)
            server.send_message(msg)
        return True
    except Exception:
        if settings.DEMO_MODE:
            logger.warning("DEMO MODE OTP for %s: %s", to_email, otp)
            return True
        logger.exception("OTP email delivery failed")
        return False


@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email).first()
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account disabled")

    otp = generate_otp()
    redis_client.setex(f"otp:{request.email}", 300, otp)

    if not send_otp_email(request.email, otp):
        redis_client.delete(f"otp:{request.email}")
        raise HTTPException(
            status_code=503,
            detail="Unable to send verification code. Check the mail configuration and retry.",
        )

    return {
        "mfa_required": True,
        "message": "OTP sent to your email",
        "otp": otp if settings.DEMO_MODE else None,
        "access_token": None,
        "refresh_token": None,
        "token_type": None,
        "role": None,
    }


@router.post("/verify-otp", response_model=TokenResponse)
def verify_otp(request: OTPVerifyRequest, db: Session = Depends(get_db)):
    stored_otp = redis_client.get(f"otp:{request.email}")
    if not stored_otp or stored_otp != request.otp:
        raise HTTPException(status_code=401, detail="Invalid or expired OTP")

    redis_client.delete(f"otp:{request.email}")
    user = db.query(User).filter(User.email == request.email).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Invalid or expired OTP")

    access_token = create_access_token({"sub": user.id, "role": user.role.value})
    refresh_token = create_refresh_token({"sub": user.id, "role": user.role.value})

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "role": user.role.value,
    }


@router.post("/refresh")
def refresh_token(request: RefreshRequest):
    try:
        payload = decode_token(request.refresh_token)
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid token type")
        access_token = create_access_token(
            {"sub": payload["sub"], "role": payload["role"]}
        )
        return {"access_token": access_token, "token_type": "bearer"}
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
