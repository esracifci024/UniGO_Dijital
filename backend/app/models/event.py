"""Etkinlik modeli.

Veritabanı satırları (app/db/tablolar.py) bu dataclass'a çevrilir.
Alan adları ön yüzdeki api.js ile aynıdır.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

from app.core.zaman import simdi
from app.models.user import OnayDurumu

# Bitiş saati girilmemiş etkinliklerin süresi bu kadar kabul edilir.
VARSAYILAN_SURE = timedelta(hours=2)


class Kategori(str, Enum):
    KONFERANS = "Konferans"
    SEMINER = "Seminer"
    KONSER = "Konser"
    ATOLYE = "Atölye"
    ETKINLIK = "Etkinlik"


class ZamanDurumu(str, Enum):
    """Etkinliğin tarihine göre durumu. Saklanmaz, her istekte hesaplanır."""

    YAKLASAN = "yaklaşan"
    DEVAM_EDIYOR = "devam ediyor"
    TAMAMLANDI = "tamamlandı"


@dataclass
class Event:
    baslik: str
    kategori: Kategori
    baslangic: datetime
    konum_adi: str
    topluluk_id: int
    aciklama: str | None = None
    bitis: datetime | None = None
    enlem: float | None = None
    boylam: float | None = None
    katilim_formu_url: str | None = None
    katilim_onayi_gerekli: bool = False  # True ise katılmak isteyenleri topluluk onaylar
    gorsel_url: str | None = None  # Storage'daki fotoğrafın adresi; yalnızca yükleme ucu değiştirir
    basvuru_acik: bool = True  # False ise sitede "Kontenjan doldu" gösterilir, form bağlantısı gizlenir
    # Etkinlikler eklendiği anda yayına girer; SKS gerekirse yayından kaldırır (reddedildi).
    onay_durumu: OnayDurumu = OnayDurumu.ONAYLANDI
    red_aciklamasi: str | None = None
    id: int | None = None
    olusturma: datetime = field(default_factory=simdi)

    @property
    def bitis_zamani(self) -> datetime:
        return self.bitis or self.baslangic + VARSAYILAN_SURE

    def zaman_durumu(self, an: datetime) -> ZamanDurumu:
        if an < self.baslangic:
            return ZamanDurumu.YAKLASAN
        if an <= self.bitis_zamani:
            return ZamanDurumu.DEVAM_EDIYOR
        return ZamanDurumu.TAMAMLANDI
