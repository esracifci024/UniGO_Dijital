"""Supabase PostgreSQL bağlantısı (UNI-37).

.env içinde DATABASE_URL boşsa bağlantı kurulmaz ve uygulama bellekteki depoları kullanır.
"""

from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings


def _surucu_ekle(url: str) -> str:
    """Supabase adresi "postgresql://" ile başlar; SQLAlchemy'ye psycopg 3 kullanmasını söyleriz."""
    for onek in ("postgresql://", "postgres://"):
        if url.startswith(onek):
            return "postgresql+psycopg://" + url[len(onek):]
    return url


@lru_cache
def get_engine() -> Engine | None:
    url = get_settings().database_url
    if not url:
        return None
    return create_engine(
        _surucu_ekle(url),
        pool_pre_ping=True,  # kopmuş bağlantıları kullanmadan önce yeniler
        # Supabase'in bağlantı havuzu (pooler) hazır sorgularla (prepared statement) sorun çıkarır.
        connect_args={"prepare_threshold": None},
    )


@lru_cache
def get_session_factory() -> sessionmaker[Session] | None:
    engine = get_engine()
    if engine is None:
        return None
    return sessionmaker(bind=engine, expire_on_commit=False)


@lru_cache
def get_read_session_factory() -> sessionmaker[Session] | None:
    """Yalnızca okuyan sorgular için. BEGIN/ROLLBACK gönderilmediğinden veritabanına yarı yarıya
    az gidilir (her gidiş geliş ~0,2 sn). Yazan işlemler get_session_factory kullanmalıdır."""
    engine = get_engine()
    if engine is None:
        return None
    return sessionmaker(bind=engine.execution_options(isolation_level="AUTOCOMMIT"), expire_on_commit=False)
