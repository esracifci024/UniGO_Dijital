"""Topluluğun başvururken yüklediği belge (UNI-59). Yalnızca SKS görür."""

import re
from dataclasses import dataclass

EN_BUYUK_BOYUT = 5 * 1024 * 1024  # 5 MB

# Dosya türü uzantıdan değil içeriğin ilk baytlarından anlaşılır.
_IMZALAR = {
    b"%PDF-": "application/pdf",
    b"\xff\xd8\xff": "image/jpeg",
    b"\x89PNG\r\n\x1a\n": "image/png",
}


@dataclass
class Belge:
    dosya_adi: str
    icerik_turu: str
    icerik: bytes


def icerik_turu_bul(icerik: bytes) -> str | None:
    return next((tur for imza, tur in _IMZALAR.items() if icerik.startswith(imza)), None)


def dosya_adi_temizle(ad: str | None) -> str:
    """Klasör yolunu ve denetim karakterlerini atar, adı kısaltır (uzantı korunur)."""
    ad = re.sub(r"[\x00-\x1f\x7f]", "", re.split(r"[\\/]", ad or "")[-1]).strip()
    return ad[-150:] or "belge"
