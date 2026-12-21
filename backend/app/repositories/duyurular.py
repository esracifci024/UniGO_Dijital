"""DEÜ duyuruları deposu.

.env içinde DATABASE_URL doluysa Supabase'deki deu_duyurulari tablosu okunur; boşsa
bellekteki (başlangıçta boş) depo kullanılır. Duyurular şimdilik yalnızca okunur;
eklemeler Supabase üzerinden yapılır.
"""

from dataclasses import dataclass, replace
from datetime import date
from threading import Lock
from typing import Protocol

from app.models.duyuru import Duyuru, DuyuruKategorisi


@dataclass
class DuyuruFiltresi:
    kategori: DuyuruKategorisi | None = None
    one_cikan: bool | None = None
    tarihten_itibaren: date | None = None  # bu günden önce bitmiş olanlar gelmez


class DuyuruRepository(Protocol):
    def list(self, filtre: DuyuruFiltresi) -> list[Duyuru]:
        """Filtreye uyan duyuruları başlangıç tarihine göre artan sırada döndürür."""
        ...


def duyuru_uyar_mi(d: Duyuru, f: DuyuruFiltresi) -> bool:
    if f.kategori and d.kategori != f.kategori:
        return False
    if f.one_cikan is not None and d.one_cikan != f.one_cikan:
        return False
    if f.tarihten_itibaren and (d.bitis_tarihi or d.baslangic_tarihi) < f.tarihten_itibaren:
        return False
    return True


class InMemoryDuyuruRepository:
    def __init__(self) -> None:
        self._duyurular: dict[int, Duyuru] = {}
        self._next_id = 1
        self._lock = Lock()

    def list(self, filtre: DuyuruFiltresi) -> list[Duyuru]:
        return sorted(
            (d for d in self._duyurular.values() if duyuru_uyar_mi(d, filtre)),
            key=lambda d: (d.baslangic_tarihi, d.id),
        )

    def add(self, duyuru: Duyuru) -> Duyuru:
        """Yalnızca testler için."""
        with self._lock:
            kayit = replace(duyuru, id=self._next_id)
            self._duyurular[kayit.id] = kayit
            self._next_id += 1
            return kayit


_repository = InMemoryDuyuruRepository()


def get_duyuru_repository() -> DuyuruRepository:
    from app.repositories.sql_duyurular import get_sql_duyuru_repository

    return get_sql_duyuru_repository() or _repository
