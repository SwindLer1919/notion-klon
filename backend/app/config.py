from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Uygulama ayarları.

    Değerler önce ortam değişkenlerinden, sonra backend/.env dosyasından okunur.
    Aşağıdaki varsayılanlar yalnızca yerel geliştirme içindir.
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Notion Klonu API"
    # HS256 için en az 32 karakter. Gerçek kullanımda .env dosyasında değiştirin.
    secret_key: str = Field(
        default="yerel-gelistirme-anahtari-uretimde-mutlaka-degistir",
        min_length=32,
    )
    database_url: str = "sqlite:///./notion.db"
    access_token_expire_minutes: int = 60 * 24


@lru_cache
def get_settings() -> Settings:
    return Settings()
