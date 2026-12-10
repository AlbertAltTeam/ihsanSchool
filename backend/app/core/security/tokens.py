from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt

from backend.app.core.config import settings


def create_access_token(user_id: UUID) -> str:
    """Создаёт JWT-токен для авторизованного пользователя."""

    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        ),
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


def decode_access_token(token: str) -> dict:
    """Проверяет подпись и срок действия JWT-токена."""

    return jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
    )
