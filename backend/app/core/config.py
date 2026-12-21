"""Uygulama ayarları. Değerler ortam değişkenlerinden veya backend/.env dosyasından okunur."""

from functools import lru_cache

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEV_JWT_SECRET = "gelistirme-icin-gizli-anahtar-uretimde-degistirin"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "UniGo API"
    app_version: str = "0.1.0"
    environment: str = "development"
    api_prefix: str = "/api/v1"

    # Ön yüzün çalıştığı adresler, virgülle ayrılmış.
    # 5500: VS Code Live Server ve `python -m http.server 5500`, 5173: Vite.
    cors_origins: str = (
        "http://localhost:5500,http://127.0.0.1:5500,"
        "http://localhost:5173,http://127.0.0.1:5173"
    )

    # Supabase PostgreSQL bağlantısı (UNI-37 ile doldurulacak).
    database_url: str | None = None

    # Etkinlik fotoğrafları için Supabase Storage (UNI-70). İkisi de boşsa yalnızca fotoğraf yükleme kapalıdır.
    # SecretStr: anahtar kayıtlara ya da hata mesajlarına yazılmaz.
    supabase_url: str | None = None
    supabase_service_key: SecretStr | None = None

    # Kimlik doğrulama (UNI-23)
    jwt_secret_key: str = DEV_JWT_SECRET
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24

    # Kayıtta kabul edilen e-posta alan adları, virgülle ayrılmış. Boş bırakılırsa her alan adı kabul edilir.
    allowed_email_domains: str = "ogr.deu.edu.tr,deu.edu.tr,gmail.com"

    # Önceden tanımlı SKS hesabı. Sunucu açılırken bu hesap yoksa oluşturulur.
    # Parola git'e girmez; yalnızca backend/.env içinde tutulur ve ekip içinde paylaşılır.
    sks_email: str | None = None
    sks_password: str | None = None
    sks_name: str = "SKS Birimi"

    # true ise sunucu açılırken örnek topluluk ve etkinlikler eklenir (yalnızca geliştirme ve demo için).
    demo_verisi: bool = False

    @field_validator("jwt_secret_key")
    @classmethod
    def _empty_secret_means_dev(cls, value: str) -> str:
        # .env içinde JWT_SECRET_KEY= boş bırakılırsa geliştirme anahtarı kullanılır.
        return value.strip() or DEV_JWT_SECRET

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def allowed_email_domain_list(self) -> list[str]:
        return [d.strip().lower() for d in self.allowed_email_domains.split(",") if d.strip()]


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    if settings.environment != "development" and settings.jwt_secret_key == DEV_JWT_SECRET:
        raise RuntimeError("JWT_SECRET_KEY geliştirme dışı ortamda değiştirilmeli.")
    return settings
