"""DEÜ'nün resmi etkinlik duyuruları (deu_duyurulari tablosu).

Bunlar topluluk etkinliği değildir; ana sayfanın üst menüsünde gösterilen, DEÜ'nün kendi
etkinliklerinden seçilmiş örneklerdir. one_cikan=True olanlar üst menüde görünür.
"""

from dataclasses import dataclass
from datetime import date
from enum import Enum


class DuyuruKategorisi(str, Enum):
    EGITIM = "egitim"
    KARIYER = "kariyer"
    KULTUR_SANAT = "kultur_sanat"
    SPOR = "spor"
    EGLENCE = "eglence"


@dataclass
class Duyuru:
    baslik: str
    kategori: DuyuruKategorisi
    baslangic_tarihi: date
    aciklama: str | None = None
    bitis_tarihi: date | None = None
    yer: str | None = None
    duzenleyen: str | None = None
    kaynak_link: str | None = None
    one_cikan: bool = False
    id: int = 0
