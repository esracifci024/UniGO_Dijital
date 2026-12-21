"""Kimlik doğrulama istek ve yanıt şemaları. Alan adları ön yüzle aynı (Türkçe)."""

from typing import Annotated

from fastapi import UploadFile
from pydantic import BaseModel, BeforeValidator, EmailStr, Field, field_validator

from app.core.config import get_settings
from app.models.belge import EN_BUYUK_BOYUT, icerik_turu_bul
from app.models.user import OnayDurumu, Rol, Sinif, User

SIFRE_KURALI = "Parola en az 8 karakter olmalı ve en az bir harf ile bir rakam içermeli."


def sifre_gecerli_mi(sifre: str) -> bool:
    return len(sifre) >= 8 and any(c.isalpha() for c in sifre) and any(c.isdigit() for c in sifre)


def _sifre_kontrol(sifre: str) -> str:
    if not sifre_gecerli_mi(sifre):
        raise ValueError(SIFRE_KURALI)
    return sifre


def _eposta_kontrol(eposta: str) -> str:
    eposta = eposta.strip().lower()
    izinli = get_settings().allowed_email_domain_list
    alan_adi = eposta.rsplit("@", 1)[-1]
    if izinli and alan_adi not in izinli:
        raise ValueError("Yalnızca şu alan adlarındaki e-postalarla kayıt olunabilir: " + ", ".join(izinli))
    return eposta


def _sayiysa_metne(value):
    """1 ile "1" aynı sınıftır; sayı gönderen form da çalışır."""
    return str(value) if type(value) is int else value


SinifAlani = Annotated[Sinif, BeforeValidator(_sayiysa_metne)]


class _KayitTemel(BaseModel):
    eposta: EmailStr
    sifre: str = Field(max_length=128)

    @field_validator("eposta")
    @classmethod
    def _eposta_alan_adi(cls, value: str) -> str:
        return _eposta_kontrol(value)

    @field_validator("sifre")
    @classmethod
    def _sifre_guclu(cls, value: str) -> str:
        return _sifre_kontrol(value)


class OgrenciKayit(_KayitTemel):
    ad_soyad: str = Field(min_length=2, max_length=100)
    bolum: str = Field(min_length=2, max_length=120)
    sinif: SinifAlani
    ilgi_alanlari: list[str] = Field(default_factory=list, max_length=20)

    @field_validator("bolum", mode="before")
    @classmethod
    def _bolum_kirp(cls, value):
        return value.strip() if isinstance(value, str) else value


class OgrenciGuncelle(BaseModel):
    """Yalnızca gönderilen alanlar değişir. Bölüm ve sınıf kayıtta olduğu gibi boş bırakılamaz."""

    ad: str = Field(default="", min_length=2, max_length=100)
    bolum: str = Field(default="", min_length=2, max_length=120)
    sinif: SinifAlani = Sinif.BIR
    ilgi_alanlari: list[Annotated[str, Field(min_length=1, max_length=50)]] = Field(default=[], max_length=20)

    @field_validator("ad", "bolum", mode="before")
    @classmethod
    def _kirp(cls, value):
        return value.strip() if isinstance(value, str) else value


class ToplulukKayit(_KayitTemel):
    """Dosya içerdiği için JSON değil, form verisi (multipart/form-data) olarak gönderilir."""

    topluluk_adi: str = Field(min_length=2, max_length=120)
    belge: UploadFile = Field(description="Topluluk belgesi: PDF, JPG ya da PNG, en fazla 5 MB. Yalnızca SKS görür")

    @field_validator("belge")
    @classmethod
    def _belge_kontrol(cls, value: UploadFile) -> UploadFile:
        icerik = value.file.read(EN_BUYUK_BOYUT + 1)
        value.file.seek(0)
        if not icerik:
            raise ValueError("Topluluk belgesi boş olamaz.")
        if len(icerik) > EN_BUYUK_BOYUT:
            raise ValueError("Topluluk belgesi en fazla 5 MB olabilir.")
        if icerik_turu_bul(icerik) is None:
            raise ValueError("Topluluk belgesi PDF, JPG ya da PNG olmalı.")
        return value


class GirisIstegi(BaseModel):
    eposta: EmailStr
    sifre: str = Field(min_length=1, max_length=128)


class KullaniciYaniti(BaseModel):
    id: int
    eposta: str
    rol: Rol
    ad: str
    onay_durumu: OnayDurumu
    bolum: str | None = None
    sinif: Sinif | None = None
    ilgi_alanlari: list[str] = []

    @classmethod
    def from_user(cls, user: User) -> "KullaniciYaniti":
        return cls(
            id=user.id,
            eposta=user.eposta,
            rol=user.rol,
            ad=user.ad,
            onay_durumu=user.onay_durumu,
            bolum=user.bolum,
            sinif=user.sinif,
            ilgi_alanlari=user.ilgi_alanlari,
        )


class TokenYaniti(BaseModel):
    access_token: str
    token_type: str = "bearer"
    kullanici: KullaniciYaniti
