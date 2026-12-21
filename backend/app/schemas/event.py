"""Etkinlik istek ve yanıt şemaları. Alan adları ön yüzdeki api.js ile aynıdır."""

from datetime import datetime

from fastapi import UploadFile
from pydantic import BaseModel, Field, field_validator, model_validator

from app.core.zaman import TR, tr_saati
from app.models.event import Event, Kategori, ZamanDurumu
from app.models.user import OnayDurumu
from app.repositories.gorseller import EN_BUYUK_BOYUT, gorsel_turu_bul

BITIS_KURALI = "Bitiş saati başlangıç saatinden sonra olmalı."
KOORDINAT_KURALI = "Enlem ve boylam birlikte girilmeli."
BAGLANTI_KURALI = "Bağlantı http:// ya da https:// ile başlamalı."
BAGLANTI_UZUNLUGU = 500


def baglanti_temizle(value):
    """Boş metni None yapar; dolu bağlantının http(s):// ile başladığını denetler (veritabanı da aynı kuralı uygular)."""
    if not isinstance(value, str):
        return value
    value = value.strip()
    if not value:
        return None
    if not value.lower().startswith(("http://", "https://")) or len(value) <= len("https://"):
        raise ValueError(BAGLANTI_KURALI)
    return value


class _EtkinlikAlanlari(BaseModel):
    @field_validator("baslangic", "bitis", check_fields=False)
    @classmethod
    def _tr_saati(cls, value: datetime | None) -> datetime | None:
        return tr_saati(value) if value else value

    @field_validator("baslik", "konum_adi", mode="before", check_fields=False)
    @classmethod
    def _bosluklari_kirp(cls, value: str | None) -> str | None:
        return value.strip() if isinstance(value, str) else value

    @field_validator("katilim_formu_url", mode="before", check_fields=False)
    @classmethod
    def _baglanti(cls, value):
        return baglanti_temizle(value)


class EtkinlikOlustur(_EtkinlikAlanlari):
    baslik: str = Field(min_length=3, max_length=150)
    aciklama: str | None = Field(default=None, max_length=2000)
    kategori: Kategori
    baslangic: datetime = Field(description="Saat dilimi verilmezse Türkiye saati sayılır, ör. 2026-12-10T14:00")
    bitis: datetime | None = Field(default=None, description="Boş bırakılırsa etkinlik 2 saat sürer")
    konum_adi: str = Field(min_length=2, max_length=200)
    enlem: float | None = Field(default=None, ge=-90, le=90)
    boylam: float | None = Field(default=None, ge=-180, le=180)
    katilim_formu_url: str | None = Field(default=None, max_length=BAGLANTI_UZUNLUGU, description="Katılım formu bağlantısı (http/https)")
    katilim_onayi_gerekli: bool = Field(default=False, description="Katılmak isteyenleri topluluk mu onaylıyor")
    basvuru_acik: bool = Field(default=True, description="False ise sitede 'Kontenjan doldu' gösterilir")

    @model_validator(mode="after")
    def _tutarlilik(self) -> "EtkinlikOlustur":
        if self.bitis and self.bitis <= self.baslangic:
            raise ValueError(BITIS_KURALI)
        if (self.enlem is None) != (self.boylam is None):
            raise ValueError(KOORDINAT_KURALI)
        return self


class EtkinlikGuncelle(_EtkinlikAlanlari):
    """Yalnızca gönderilen alanlar değişir. Tutarlılık, mevcut etkinlikle birleştirildikten sonra denetlenir."""

    baslik: str | None = Field(default=None, min_length=3, max_length=150)
    aciklama: str | None = Field(default=None, max_length=2000)
    kategori: Kategori | None = None
    baslangic: datetime | None = None
    bitis: datetime | None = None
    konum_adi: str | None = Field(default=None, min_length=2, max_length=200)
    enlem: float | None = Field(default=None, ge=-90, le=90)
    boylam: float | None = Field(default=None, ge=-180, le=180)
    katilim_formu_url: str | None = Field(default=None, max_length=BAGLANTI_UZUNLUGU)
    katilim_onayi_gerekli: bool | None = None
    basvuru_acik: bool | None = None


class GorselYukle(BaseModel):
    """Form verisi (multipart/form-data) olarak gönderilir."""

    gorsel: UploadFile = Field(description="JPG, PNG ya da WEBP; en fazla 3 MB")

    @field_validator("gorsel")
    @classmethod
    def _gorsel_kontrol(cls, value: UploadFile) -> UploadFile:
        icerik = value.file.read(EN_BUYUK_BOYUT + 1)
        value.file.seek(0)
        if not icerik:
            raise ValueError("Fotoğraf boş olamaz.")
        if len(icerik) > EN_BUYUK_BOYUT:
            raise ValueError("Fotoğraf en fazla 3 MB olabilir.")
        if gorsel_turu_bul(icerik) is None:
            raise ValueError("Fotoğraf JPG, PNG ya da WEBP olmalı.")
        return value


class TakvimKaydiYaniti(BaseModel):
    etkinlik_id: int
    yeni_kayit: bool = Field(description="False ise etkinlik zaten takvimde kayıtlıydı")
    mesaj: str = Field(description="Ekranda gösterilebilecek Türkçe mesaj")


class EtkinlikYaniti(BaseModel):
    id: int
    baslik: str
    aciklama: str | None
    kategori: Kategori
    baslangic: datetime
    bitis: datetime
    konum_adi: str
    enlem: float | None
    boylam: float | None
    topluluk_id: int
    topluluk: str = Field(description="Topluluğun adı")
    durum: ZamanDurumu = Field(description="Tarihe göre: yaklaşan, devam ediyor, tamamlandı")
    katilim_formu_url: str | None = Field(description="Başvurular kapalıysa ziyaretçilere gösterilmez")
    katilim_onayi_gerekli: bool
    basvuru_acik: bool = Field(description="False ise 'Kontenjan doldu' gösterilir")
    gorsel_url: str | None = Field(description="Etkinlik fotoğrafının adresi; yoksa null")
    onay_durumu: OnayDurumu = Field(description="onaylandi: yayında, reddedildi: SKS yayından kaldırdı, bekliyor: eski kayıtlar")
    red_aciklamasi: str | None = None

    @classmethod
    def from_event(cls, e: Event, topluluk_adi: str, an: datetime, yonetici: bool = False) -> "EtkinlikYaniti":
        """yonetici: etkinliğin sahibi topluluk ya da SKS; başvurular kapalıyken de form bağlantısını görür."""
        return cls(
            id=e.id,
            baslik=e.baslik,
            aciklama=e.aciklama,
            kategori=e.kategori,
            baslangic=e.baslangic.astimezone(TR),
            bitis=e.bitis_zamani.astimezone(TR),
            konum_adi=e.konum_adi,
            enlem=e.enlem,
            boylam=e.boylam,
            topluluk_id=e.topluluk_id,
            topluluk=topluluk_adi,
            durum=e.zaman_durumu(an),
            katilim_formu_url=e.katilim_formu_url if (e.basvuru_acik or yonetici) else None,
            katilim_onayi_gerekli=e.katilim_onayi_gerekli,
            basvuru_acik=e.basvuru_acik,
            gorsel_url=e.gorsel_url,
            onay_durumu=e.onay_durumu,
            red_aciklamasi=e.red_aciklamasi,
        )
