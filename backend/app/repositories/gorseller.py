"""Etkinlik (UNI-70) ve topluluk (UNI-72) fotoğraflarının Supabase Storage'a yüklenmesi.

.env içinde SUPABASE_URL ve SUPABASE_SERVICE_KEY yoksa get_..._deposu None döner: fotoğraf
yüklenemez, uygulamanın geri kalanı çalışır. Anahtar gizlidir; yalnızca backend kullanır.
"""

import logging
from functools import lru_cache
from typing import Protocol
from uuid import uuid4

import httpx

from app.core.config import get_settings

logger = logging.getLogger("unigo.gorseller")

KLASOR = "etkinlik-gorselleri"
TOPLULUK_KLASORU = "topluluk-gorselleri"
EN_BUYUK_BOYUT = 3 * 1024 * 1024  # 3 MB (Storage klasörlerinin sınırı da aynı)
_UZANTILAR = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}


class DepolamaHatasi(Exception):
    """Dosya Storage'a yüklenemedi."""


def gorsel_turu_bul(icerik: bytes) -> str | None:
    """Dosya türünü uzantıdan değil içeriğin ilk baytlarından anlar."""
    if icerik.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if icerik.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if icerik[:4] == b"RIFF" and icerik[8:12] == b"WEBP":
        return "image/webp"
    return None


class GorselDeposu(Protocol):
    def yukle(self, icerik: bytes, tur: str) -> str:
        """Dosyayı rastgele bir adla yükler, herkese açık adresini döndürür. Olmazsa DepolamaHatasi verir."""
        ...

    def sil(self, url: str | None) -> None:
        """Daha önce yüklenmiş dosyayı siler. Silinemezse hata vermez, kayda yazar."""
        ...


class SupabaseGorselDeposu:
    def __init__(self, url: str, anahtar: str, istemci: httpx.Client | None = None, klasor: str = KLASOR) -> None:
        kok = url.strip().rstrip("/") + "/storage/v1/object"
        self._yukleme = f"{kok}/{klasor}/"
        self._acik = f"{kok}/public/{klasor}/"
        self._istemci = istemci or httpx.Client(timeout=30)
        self._basliklar = {"Authorization": f"Bearer {anahtar}", "apikey": anahtar}

    def yukle(self, icerik: bytes, tur: str) -> str:
        ad = f"{uuid4().hex}.{_UZANTILAR[tur]}"
        try:
            r = self._istemci.post(
                self._yukleme + ad, content=icerik,
                headers={**self._basliklar, "Content-Type": tur, "Cache-Control": "max-age=31536000"},
            )
        except httpx.HTTPError as exc:
            logger.error("Fotoğraf yüklenemedi: %s", type(exc).__name__)
            raise DepolamaHatasi from exc
        if r.is_error:
            logger.error("Fotoğraf yüklenemedi: Storage %s döndü. %s", r.status_code, r.text[:200])
            raise DepolamaHatasi
        return self._acik + ad

    def sil(self, url: str | None) -> None:
        if not url or not url.startswith(self._acik):
            return  # başka bir yerdeki adres; bizim dosyamız değil
        try:
            r = self._istemci.delete(self._yukleme + url.removeprefix(self._acik), headers=self._basliklar)
            if r.is_error:
                logger.warning("Eski fotoğraf silinemedi: Storage %s döndü.", r.status_code)
        except httpx.HTTPError as exc:
            logger.warning("Eski fotoğraf silinemedi: %s", type(exc).__name__)


def _depo(klasor: str) -> GorselDeposu | None:
    ayarlar = get_settings()
    anahtar = ayarlar.supabase_service_key.get_secret_value().strip() if ayarlar.supabase_service_key else ""
    if not (ayarlar.supabase_url or "").strip() or not anahtar:
        return None
    return SupabaseGorselDeposu(ayarlar.supabase_url, anahtar, klasor=klasor)


@lru_cache
def get_gorsel_deposu() -> GorselDeposu | None:
    """Etkinlik fotoğrafları."""
    return _depo(KLASOR)


@lru_cache
def get_topluluk_gorsel_deposu() -> GorselDeposu | None:
    """Topluluk fotoğrafları (kullanicilar.logo_url)."""
    return _depo(TOPLULUK_KLASORU)
