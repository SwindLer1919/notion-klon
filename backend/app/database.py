import sqlite3
from collections.abc import Iterator
from datetime import UTC, datetime

from sqlalchemy import DateTime, create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.types import TypeDecorator

from app.config import get_settings

settings = get_settings()

# check_same_thread=False: FastAPI istekleri farklı thread'lerde çalışabildiği için gerekli.
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(bind=engine, autoflush=False)


@event.listens_for(Engine, "connect")
def _enable_sqlite_foreign_keys(dbapi_connection, _connection_record) -> None:
    """SQLite yabancı anahtarları varsayılan olarak denetlemez; her bağlantıda açıyoruz.

    Böylece ON DELETE CASCADE / SET NULL kuralları gerçekten uygulanır.
    """
    if isinstance(dbapi_connection, sqlite3.Connection):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


class Base(DeclarativeBase):
    pass


def utcnow() -> datetime:
    return datetime.now(UTC)


class UTCDateTime(TypeDecorator):
    """Tarihleri her zaman UTC olarak saklayıp UTC olarak geri veren sütun tipi.

    SQLite saat dilimi bilgisi tutmaz; bu tip olmadan okunan tarihler
    "naive" (saat dilimsiz) gelir ve karşılaştırmalarda hata çıkarır.
    """

    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("Saat dilimi olmayan tarih kaydedilemez; datetime.now(UTC) kullanın.")
        return value.astimezone(UTC).replace(tzinfo=None)

    def process_result_value(self, value: datetime | None, dialect) -> datetime | None:
        if value is None:
            return None
        return value.replace(tzinfo=UTC)


def get_db() -> Iterator[Session]:
    """Her istek için bir veritabanı oturumu açar ve istek bitince kapatır."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Modellere karşılık gelen tabloları (yoksa) oluşturur."""
    import app.models  # noqa: F401  (modellerin Base.metadata'ya kaydolması için)

    Base.metadata.create_all(bind=engine)
