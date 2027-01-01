from google.auth.exceptions import GoogleAuthError
from google.auth.transport import requests
from google.oauth2 import id_token
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import User


def authenticate_google_user(db: Session, credential: str) -> User:
    if not settings.google_client_id:
        raise RuntimeError("Google authentication is not configured.")

    try:
        identity = id_token.verify_oauth2_token(
            credential,
            requests.Request(),
            settings.google_client_id,
        )
    except (ValueError, GoogleAuthError) as exc:
        raise ValueError("Invalid Google identity token.") from exc

    if not identity.get("email_verified"):
        raise ValueError("Google email is not verified.")

    google_sub = identity.get("sub")
    email = identity.get("email", "").strip().lower()

    if not google_sub or not email:
        raise ValueError("Google account information is incomplete.")

    user = db.scalar(select(User).where(User.google_sub == google_sub))

    if user is None:
        user = db.scalar(select(User).where(User.email == email))

    if user is None:
        user = User(
            email=email,
            full_name=identity.get("name"),
            google_sub=google_sub,
            auth_provider="google",
            is_email_verified=True,
        )
        db.add(user)
    else:
        if user.google_sub and user.google_sub != google_sub:
            raise ValueError("This email is linked to another Google account.")

        user.google_sub = google_sub
        user.is_email_verified = True
        user.full_name = user.full_name or identity.get("name")
        user.auth_provider = "google"

    db.commit()
    db.refresh(user)
    return user
