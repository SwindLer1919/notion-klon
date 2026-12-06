import os

# Testler gerçek notion.db dosyasına asla dokunmasın: uygulama import edilmeden
# önce varsayılan veritabanını bellek içi SQLite yapıyoruz.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "testler-icin-en-az-otuz-iki-karakterlik-anahtar"

from collections.abc import Callable, Iterator  # noqa: E402

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.engine import Engine  # noqa: E402
from sqlalchemy.orm import Session, sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

import app.models  # noqa: E402, F401  (tabloların metadata'ya kaydolması için)
from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Page, User  # noqa: E402


@pytest.fixture
def engine() -> Iterator[Engine]:
    """Her test için boş, bellek içi bir veritabanı.

    StaticPool tüm bağlantıların aynı bellek içi veritabanını görmesini sağlar.
    """
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=test_engine)
    yield test_engine
    test_engine.dispose()


@pytest.fixture
def session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, autoflush=False)


@pytest.fixture
def db(session_factory: sessionmaker[Session]) -> Iterator[Session]:
    """Testin doğrudan kullanabileceği veritabanı oturumu."""
    session = session_factory()
    yield session
    session.close()


@pytest.fixture
def client(session_factory: sessionmaker[Session]) -> Iterator[TestClient]:
    """API'ye istek atan test istemcisi; uygulama test veritabanını kullanır."""

    def override_get_db() -> Iterator[Session]:
        session = session_factory()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def make_user(db: Session) -> Callable[..., User]:
    """Test için kullanıcı oluşturan yardımcı."""
    counter = 0

    def _make_user(email: str | None = None, display_name: str = "Test Kullanıcı") -> User:
        nonlocal counter
        counter += 1
        user = User(
            email=email or f"kullanici{counter}@ornek.com",
            hashed_password="sifrelenmis-deger",
            display_name=display_name,
        )
        db.add(user)
        db.commit()
        return user

    return _make_user


TEST_PASSWORD = "gizli-sifre-123"


@pytest.fixture
def register(client: TestClient) -> Callable[..., dict]:
    """API üzerinden kullanıcı kaydeder, giriş yapar ve Authorization başlığını döndürür."""
    counter = 0

    def _register(email: str | None = None, password: str = TEST_PASSWORD) -> dict[str, str]:
        nonlocal counter
        counter += 1
        email = email or f"api{counter}@ornek.com"
        response = client.post(
            "/api/auth/register",
            json={"email": email, "password": password, "display_name": f"Kullanıcı {counter}"},
        )
        assert response.status_code == 201, response.text
        response = client.post("/api/auth/login", data={"username": email, "password": password})
        assert response.status_code == 200, response.text
        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    return _register


@pytest.fixture
def auth_headers(register: Callable[..., dict]) -> dict[str, str]:
    """Giriş yapmış hazır bir kullanıcının Authorization başlığı."""
    return register()


@pytest.fixture
def make_page(db: Session) -> Callable[..., Page]:
    """Test için sayfa oluşturan yardımcı."""

    def _make_page(owner: User, title: str = "", parent: Page | None = None, **fields) -> Page:
        page = Page(owner=owner, title=title, parent=parent, **fields)
        db.add(page)
        db.commit()
        return page

    return _make_page
