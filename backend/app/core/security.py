"""Parola hashleme ve JWT erişim belirteci işlemleri."""

from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.core.config import get_settings

# Argon2 ile hashleme (pwdlib'in önerdiği ayarlar).
_password_hash = PasswordHash.recommended()

# Kullanıcı bulunamadığında da hash doğrulaması yapıp yanıt süresinden e-posta tahmin edilmesini önler.
_DUMMY_HASH = _password_hash.hash("unigo-olmayan-kullanici")


def hash_password(password: str) -> str:
    return _password_hash.hash(password)


def verify_password(password: str, password_hash: str | None) -> bool:
    if password_hash is None:
        _password_hash.verify(password, _DUMMY_HASH)
        return False
    return _password_hash.verify(password, password_hash)


def create_access_token(user_id: int, role: str) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "rol": role,
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_expire_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict:
    """Geçersiz ya da süresi dolmuş belirteçte jwt.PyJWTError fırlatır."""
    settings = get_settings()
    return jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
        options={"require": ["sub", "exp"]},
    )
