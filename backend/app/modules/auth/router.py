from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.core.security.dependencies import get_current_user
from backend.app.core.security.passwords import verify_password
from backend.app.core.security.tokens import create_access_token
from backend.app.db.session import SessionLocal
from backend.app.modules.auth.schemas import TokenResponse
from backend.app.modules.users.models import User


router = APIRouter(prefix="/api/auth", tags=["Авторизация"])

MAX_LOGIN_ATTEMPTS = 5
LOCK_DURATION_MINUTES = 15


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/login", response_model=TokenResponse)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = db.scalar(
        select(User).where(User.username == form_data.username)
    )

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Неверный логин или пароль",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if user is None or not user.is_active or user.is_locked:
        raise credentials_exception

    now = datetime.now(timezone.utc)

    if user.locked_until is not None:
        if user.locked_until > now:
            raise credentials_exception

        user.locked_until = None
        user.failed_login_attempts = 0

    if not verify_password(form_data.password, user.password_hash):
        user.failed_login_attempts += 1

        if user.failed_login_attempts >= MAX_LOGIN_ATTEMPTS:
            user.locked_until = now + timedelta(
                minutes=LOCK_DURATION_MINUTES
            )

        db.commit()
        raise credentials_exception

    user.failed_login_attempts = 0
    user.locked_until = None
    user.last_login_at = now

    db.commit()

    return TokenResponse(
        access_token=create_access_token(user.id),
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.get("/me")
def read_current_user(
    current_user: User = Depends(get_current_user),
):
    return {
        "id": str(current_user.id),
        "username": current_user.username,
        "last_login_at": current_user.last_login_at,
    }
