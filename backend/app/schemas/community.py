"""Topluluk profili şemaları. Topluluklar, rolü 'topluluk' olan kullanıcı hesaplarıdır."""

from pydantic import BaseModel, Field, field_validator

from app.models.user import OnayDurumu, User
from app.schemas.event import BAGLANTI_UZUNLUGU, EtkinlikYaniti, baglanti_temizle


class ToplulukYaniti(BaseModel):
    id: int
    ad: str
    aciklama: str | None
    basvuru_url: str | None = Field(description="Üyelik/başvuru bağlantısı")
    logo_url: str | None = Field(default=None, description="Topluluk logosunun adresi; yoksa null (arayüz baş harfleri gösterir)")
    onay_durumu: OnayDurumu
    etkinlik_sayisi: int = Field(description="Onaylanmış etkinlik sayısı")

    @classmethod
    def from_user(cls, user: User, etkinlik_sayisi: int) -> "ToplulukYaniti":
        return cls(
            id=user.id,
            ad=user.ad,
            aciklama=user.aciklama,
            basvuru_url=user.basvuru_url,
            logo_url=user.logo_url,
            onay_durumu=user.onay_durumu,
            etkinlik_sayisi=etkinlik_sayisi,
        )


class ToplulukDetay(ToplulukYaniti):
    etkinlikler: list[EtkinlikYaniti] = Field(description="Onaylanmış etkinlikler, tarih sırasıyla")


class ToplulukGuncelle(BaseModel):
    ad: str | None = Field(default=None, min_length=2, max_length=120)
    aciklama: str | None = Field(default=None, max_length=1000)
    basvuru_url: str | None = Field(default=None, max_length=BAGLANTI_UZUNLUGU, description="Boş gönderilirse bağlantı kaldırılır")
    logo_url: str | None = Field(default=None, max_length=BAGLANTI_UZUNLUGU, description="Logo adresi (https); boş gönderilirse logo kaldırılır")

    @field_validator("ad", mode="before")
    @classmethod
    def _kirp(cls, value):
        return value.strip() if isinstance(value, str) else value

    @field_validator("basvuru_url", "logo_url", mode="before")
    @classmethod
    def _baglanti(cls, value):
        return baglanti_temizle(value)
