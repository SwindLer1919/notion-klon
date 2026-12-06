from datetime import timedelta

import pytest
from sqlalchemy import select

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.models import User

PASSWORD = "gizli-sifre-123"


def register(client, email="ogrenci@ornek.com", password=PASSWORD, display_name="Öğrenci"):
    return client.post(
        "/api/auth/register",
        json={"email": email, "password": password, "display_name": display_name},
    )


def login(client, email="ogrenci@ornek.com", password=PASSWORD):
    return client.post("/api/auth/login", data={"username": email, "password": password})


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


# ---------- Yardımcı fonksiyonlar ----------


def test_password_hash_round_trip():
    hashed = hash_password(PASSWORD)

    assert hashed != PASSWORD
    assert verify_password(PASSWORD, hashed)
    assert not verify_password("yanlis-sifre", hashed)


def test_token_round_trip():
    assert decode_access_token(create_access_token(42)) == 42


@pytest.mark.parametrize("token", ["", "abc", "a.b.c"])
def test_malformed_token_is_rejected(token):
    assert decode_access_token(token) is None


def test_expired_token_is_rejected():
    token = create_access_token(42, expires_delta=timedelta(seconds=-1))

    assert decode_access_token(token) is None


# ---------- Kayıt ----------


def test_register_creates_user(client, db):
    response = register(client, email="Ogrenci@Ornek.com", display_name="  Ayşe  ")

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "ogrenci@ornek.com"
    assert body["display_name"] == "Ayşe"
    assert set(body) == {"id", "email", "display_name", "created_at"}  # şifre özeti sızmıyor

    user = db.scalar(select(User).where(User.email == "ogrenci@ornek.com"))
    assert user.hashed_password != PASSWORD
    assert verify_password(PASSWORD, user.hashed_password)


def test_register_duplicate_email_is_rejected(client):
    assert register(client).status_code == 201

    response = register(client, email="OGRENCI@ornek.com")

    assert response.status_code == 409


@pytest.mark.parametrize(
    "payload",
    [
        {"email": "gecersiz-eposta", "password": PASSWORD, "display_name": "A"},
        {"email": "a@ornek.com", "password": "kisa", "display_name": "A"},
        {"email": "a@ornek.com", "password": PASSWORD, "display_name": "   "},
        {"email": "a@ornek.com", "password": PASSWORD},
    ],
    ids=["gecersiz-eposta", "kisa-sifre", "bos-isim", "eksik-alan"],
)
def test_register_validation(client, payload):
    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 422


# ---------- Giriş ----------


def test_login_returns_token(client):
    register(client)

    response = login(client)

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert decode_access_token(body["access_token"]) is not None


def test_login_email_is_case_insensitive(client):
    register(client)

    assert login(client, email="  OGRENCI@Ornek.com ").status_code == 200


def test_login_wrong_password(client):
    register(client)

    response = login(client, password="yanlis-sifre")

    assert response.status_code == 401
    assert response.json()["detail"] == "E-posta veya şifre hatalı"


def test_login_unknown_email_gives_same_error(client):
    response = login(client, email="yok@ornek.com")

    assert response.status_code == 401
    assert response.json()["detail"] == "E-posta veya şifre hatalı"


# ---------- Giriş yapmış kullanıcı (/me) ----------


def test_me_returns_current_user(client, auth_headers):
    response = client.get("/api/auth/me", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["email"].endswith("@ornek.com")


def test_me_without_token(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_me_with_invalid_token(client):
    response = client.get("/api/auth/me", headers=bearer("sahte-token"))

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_me_with_expired_token(client):
    user_id = register(client).json()["id"]
    token = create_access_token(user_id, expires_delta=timedelta(seconds=-1))

    assert client.get("/api/auth/me", headers=bearer(token)).status_code == 401


def test_me_with_token_of_deleted_user(client, db):
    user_id = register(client).json()["id"]
    token = login(client).json()["access_token"]
    db.delete(db.get(User, user_id))
    db.commit()

    assert client.get("/api/auth/me", headers=bearer(token)).status_code == 401
