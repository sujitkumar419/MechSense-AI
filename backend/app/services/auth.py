import secrets
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_secret, verify_secret
from app.models import EmailOTP, User


MAX_OTP_ATTEMPTS = 5


def send_otp_email(email: str, otp: str) -> None:
    if not all([
        settings.smtp_host,
        settings.smtp_username,
        settings.smtp_password,
        settings.smtp_from_email,
    ]):
        raise RuntimeError("Email SMTP is not configured.")

    message = EmailMessage()
    message["Subject"] = "MechSense-AI Email Verification"
    message["From"] = settings.smtp_from_email
    message["To"] = email
    message.set_content(
        f"Your MechSense-AI verification code is {otp}.\n\n"
        f"This code expires in {settings.otp_expire_minutes} minutes.\n"
        "Do not share this code with anyone."
    )

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=15) as server:
        server.starttls()
        server.login(settings.smtp_username, settings.smtp_password)
        server.send_message(message)


def request_email_otp(db: Session, email: str) -> User:
    email = email.strip().lower()
    now = datetime.now(timezone.utc)

    if not all([
        settings.smtp_username,
        settings.smtp_password,
        settings.smtp_from_email,
    ]):
        raise RuntimeError("Email SMTP is not configured.")

    user = db.scalar(select(User).where(User.email == email))

    if user is None:
        user = User(
            email=email,
            auth_provider="email",
            is_email_verified=False,
        )
        db.add(user)
        db.flush()

    latest_otp = db.scalar(
        select(EmailOTP)
        .where(EmailOTP.user_id == user.id, EmailOTP.is_used.is_(False))
        .order_by(EmailOTP.created_at.desc())
    )

    if latest_otp is not None:
        elapsed = (now - latest_otp.last_sent_at).total_seconds()
        if elapsed < settings.otp_resend_cooldown_seconds:
            raise ValueError("Please wait before requesting another OTP.")

        latest_otp.is_used = True

    otp = f"{secrets.randbelow(1_000_000):06d}"
    otp_record = EmailOTP(
        user_id=user.id,
        otp_hash=hash_secret(otp),
        expires_at=now + timedelta(minutes=settings.otp_expire_minutes),
        attempts=0,
        last_sent_at=now,
        is_used=False,
    )
    db.add(otp_record)

    try:
        send_otp_email(email, otp)
        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(user)
    return user


def verify_email_otp(db: Session, email: str, otp: str) -> User | None:
    email = email.strip().lower()
    user = db.scalar(select(User).where(User.email == email))

    if user is None:
        return None

    record = db.scalar(
        select(EmailOTP)
        .where(
            EmailOTP.user_id == user.id,
            EmailOTP.is_used.is_(False),
        )
        .order_by(EmailOTP.created_at.desc())
    )

    if record is None:
        return None

    now = datetime.now(timezone.utc)
    expires_at = record.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= now or record.attempts >= MAX_OTP_ATTEMPTS:
        record.is_used = True
        db.commit()
        return None

    record.attempts += 1

    if not verify_secret(otp, record.otp_hash):
        if record.attempts >= MAX_OTP_ATTEMPTS:
            record.is_used = True
        db.commit()
        return None

    record.is_used = True
    user.is_email_verified = True
    db.commit()
    db.refresh(user)
    return user
