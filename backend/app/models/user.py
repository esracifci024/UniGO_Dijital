"""Kullanıcı modeli.

Şimdilik sade bir dataclass. UNI-37'de Supabase/SQLAlchemy modeli geldiğinde
aynı alan adlarıyla ORM modeline taşınacak.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class Rol(str, Enum):
    OGRENCI = "ogrenci"
    TOPLULUK = "topluluk"
    SKS = "sks"


class Sinif(str, Enum):
    """Öğrencinin sınıfı. Değerler ekrandaki seçeneklerle aynıdır."""

    HAZIRLIK = "Hazırlık"
    BIR = "1"
    IKI = "2"
    UC = "3"
    DORT = "4"
    BES = "5"
    ALTI = "6"
    YUKSEK_LISANS = "Yüksek Lisans"


class OnayDurumu(str, Enum):
    BEKLIYOR = "bekliyor"
    ONAYLANDI = "onaylandi"
    REDDEDILDI = "reddedildi"


@dataclass
class User:
    eposta: str
    sifre_hash: str
    rol: Rol
    ad: str  # Öğrencide ad soyad, toplulukta topluluk adı
    onay_durumu: OnayDurumu = OnayDurumu.ONAYLANDI
    bolum: str | None = None
    sinif: Sinif | None = None
    ilgi_alanlari: list[str] = field(default_factory=list)
    aciklama: str | None = None
    red_aciklamasi: str | None = None  # SKS topluluk başvurusunu reddederken yazdığı açıklama
    basvuru_url: str | None = None  # Topluluğun üyelik/başvuru bağlantısı
    logo_url: str | None = None  # Topluluk logosunun adresi
    id: int | None = None
    olusturma: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
