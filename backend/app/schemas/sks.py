"""SKS onay akışı, özet ve rapor şemaları (UNI-39)."""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.models.event import Kategori
from app.models.user import OnayDurumu


class RetIstegi(BaseModel):
    aciklama: str = Field(min_length=3, max_length=500, description="Reddetme gerekçesi; topluluğa gösterilir")

    @field_validator("aciklama", mode="before")
    @classmethod
    def _kirp(cls, value):
        return value.strip() if isinstance(value, str) else value


class ToplulukBasvurusu(BaseModel):
    """SKS'nin gördüğü topluluk bilgisi; iletişim için e-posta dahildir."""

    id: int
    ad: str
    eposta: str
    aciklama: str | None
    basvuru_url: str | None = Field(description="Üyelik/başvuru bağlantısı")
    belge_adi: str | None = Field(description="Başvuru belgesinin dosya adı; belge yoksa null")
    onay_durumu: OnayDurumu
    red_aciklamasi: str | None
    basvuru_tarihi: datetime
    etkinlik_sayisi: int = Field(description="Yayından kaldırılanlar dahil tüm etkinlikleri")


class ToplulukFaaliyeti(BaseModel):
    id: int
    ad: str
    onay_durumu: OnayDurumu
    toplam_etkinlik: int
    onayli_etkinlik: int
    bekleyen_etkinlik: int
    yaklasan_etkinlik: int
    son_etkinlik: datetime | None = Field(description="En son yapılmış ya da yapılacak onaylı etkinliğin başlangıcı")
    aktif: bool = Field(description="Yaklaşan ya da son 90 gün içinde yapılmış onaylı etkinliği var mı")


class KategoriSayisi(BaseModel):
    kategori: Kategori
    etkinlik_sayisi: int


class SksOzeti(BaseModel):
    bekleyen_topluluk: int
    bekleyen_etkinlik: int
    onayli_topluluk: int
    onayli_etkinlik: int
    yaklasan_etkinlik: int
    reddedilen_etkinlik: int
    kategoriler: list[KategoriSayisi] = Field(description="Yayındaki etkinlikler; en çok etkinliği olan kategori önce")
    topluluklar: list[ToplulukFaaliyeti]
