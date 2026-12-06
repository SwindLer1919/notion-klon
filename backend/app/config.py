from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Uygulama ayarları.

    Değerler önce ortam değişkenlerinden, sonra backend/.env dosyasından okunur.
    Aşağıdaki varsayılanlar yalnızca yerel geliştirme içindir.
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Notion Klonu API"
    secret_key: str = "dev-secret-degistir"
    database_url: str = "sqlite:///./notion.db"
    access_token_expire_minutes: int = 60 * 24


@lru_cache
def get_settings() -> Settings:
    return Settings()
