"""Öğrencilerin takvimlerine kaydettiği etkinlikler (UNI-64).

.env içinde DATABASE_URL doluysa Supabase'deki takvim_kayitlari tablosu, boşsa bellekteki depo kullanılır.
"""

from threading import Lock
from typing import Protocol


class TakvimRepository(Protocol):
    def ekle(self, kullanici_id: int, etkinlik_id: int) -> bool:
        """Kaydı ekler. Etkinlik zaten kayıtlıysa False döner; etkinlik silinmişse KeyError verir."""
        ...

    def sil(self, kullanici_id: int, etkinlik_id: int) -> None:
        """Kaydı siler; kayıt yoksa hata vermez."""
        ...

    def etkinlik_idleri(self, kullanici_id: int) -> set[int]: ...


class InMemoryTakvimRepository:
    def __init__(self) -> None:
        self._kayitlar: set[tuple[int, int]] = set()
        self._lock = Lock()

    def ekle(self, kullanici_id: int, etkinlik_id: int) -> bool:
        with self._lock:
            if (kullanici_id, etkinlik_id) in self._kayitlar:
                return False
            self._kayitlar.add((kullanici_id, etkinlik_id))
            return True

    def sil(self, kullanici_id: int, etkinlik_id: int) -> None:
        with self._lock:
            self._kayitlar.discard((kullanici_id, etkinlik_id))

    def etkinlik_idleri(self, kullanici_id: int) -> set[int]:
        with self._lock:
            return {e for k, e in self._kayitlar if k == kullanici_id}


_repository = InMemoryTakvimRepository()


def get_takvim_repository() -> TakvimRepository:
    from app.repositories.sql_depolar import get_sql_takvim_repository

    return get_sql_takvim_repository() or _repository
