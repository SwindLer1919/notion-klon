from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.config import get_settings

ALGORITHM = "HS256"

# Argon2 ile şifre özetleme (pwdlib'in önerdiği ayarlar).
password_hash = PasswordHash.recommended()

# Var olmayan bir e-postayla giriş denendiğinde de bir doğrulama yapıyoruz;
# böylece cevap süresinden "bu e-posta kayıtlı mı" bilgisi sızmaz.
DUMMY_HASH = password_hash.hash("zamanlama-saldirisina-karsi-sahte-sifre")


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)


def create_access_token(user_id: int, expires_delta: timedelta | None = None) -> str:
    settings = get_settings()
    now = datetime.now(UTC)
    if expires_delta is None:
        expires_delta = timedelta(minutes=settings.access_token_expire_minutes)
    payload = {
        "sub": str(user_id),  # JWT standardına göre "sub" metin olmalı
        "iat": now,
        "exp": now + expires_delta,
    }
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)


def decode_access_token(token: str) -> int | None:
    """Token geçerliyse kullanıcı id'sini, değilse None döndürür.

    Süresi dolmuş, imzası bozuk veya biçimi hatalı token'lar geçersiz sayılır.
    """
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
        return int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        return None
