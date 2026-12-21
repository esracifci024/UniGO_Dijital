"""Topluluk belgeleri deposu (UNI-59).

.env içinde DATABASE_URL doluysa Supabase'deki topluluk_belgeleri tablosu, boşsa bellekteki depo kullanılır.
"""

from typing import Protocol

from app.models.belge import Belge


class BelgeRepository(Protocol):
    def ekle(self, topluluk_id: int, belge: Belge) -> None: ...

    def getir(self, topluluk_id: int) -> Belge | None: ...

    def adlar(self) -> dict[int, str]:
        """Topluluk numarası -> dosya adı. Listeler için; dosya içeriklerini okumaz."""
        ...

    def sil(self, topluluk_id: int) -> None: ...


class InMemoryBelgeRepository:
    def __init__(self) -> None:
        self._belgeler: dict[int, Belge] = {}

    def ekle(self, topluluk_id: int, belge: Belge) -> None:
        self._belgeler[topluluk_id] = belge

    def getir(self, topluluk_id: int) -> Belge | None:
        return self._belgeler.get(topluluk_id)

    def adlar(self) -> dict[int, str]:
        return {i: b.dosya_adi for i, b in self._belgeler.items()}

    def sil(self, topluluk_id: int) -> None:
        self._belgeler.pop(topluluk_id, None)


_repository = InMemoryBelgeRepository()


def get_belge_repository() -> BelgeRepository:
    from app.repositories.sql_depolar import get_sql_belge_repository

    return get_sql_belge_repository() or _repository
