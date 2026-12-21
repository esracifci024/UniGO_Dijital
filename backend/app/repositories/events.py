"""Etkinlik deposu.

Uç noktalar etkinliklere yalnızca bu arayüz üzerinden erişir. Şu an veriler bellekte tutulur.
UNI-37'de aynı metotlara sahip bir SQLAlchemy deposu yazılıp `get_event_repository` onu
döndürecek. `EtkinlikFiltresi` alanları SQL'de doğrudan WHERE koşullarına karşılık gelir.
"""

from dataclasses import dataclass, replace
from datetime import date
from threading import Lock
from typing import Protocol

from app.core.zaman import tr_kucuk
from app.models.event import Event, Kategori
from app.models.user import OnayDurumu


@dataclass
class EtkinlikFiltresi:
    kategori: Kategori | None = None
    tarihten_itibaren: date | None = None  # baslangic tarihi bu günden önce olmayanlar
    konum: str | None = None  # konum_adi içinde geçen metin
    arama: str | None = None  # baslik, aciklama ya da konum_adi içinde geçen metin
    topluluk_id: int | None = None
    onay_durumu: OnayDurumu | None = None


class EventRepository(Protocol):
    def get(self, event_id: int) -> Event | None: ...

    def list(self, filtre: EtkinlikFiltresi) -> list[Event]:
        """Filtreye uyan etkinlikleri başlangıç saatine göre artan sırada döndürür."""
        ...

    def add(self, event: Event) -> Event: ...

    def update(self, event: Event) -> Event: ...

    def delete(self, event_id: int) -> None: ...


def _uyar(e: Event, f: EtkinlikFiltresi) -> bool:
    if f.kategori and e.kategori != f.kategori:
        return False
    if f.tarihten_itibaren and e.baslangic.date() < f.tarihten_itibaren:
        return False
    if f.topluluk_id is not None and e.topluluk_id != f.topluluk_id:
        return False
    if f.onay_durumu and e.onay_durumu != f.onay_durumu:
        return False
    if f.konum and tr_kucuk(f.konum) not in tr_kucuk(e.konum_adi):
        return False
    if f.arama:
        aranan = tr_kucuk(f.arama)
        metin = tr_kucuk(" ".join(filter(None, [e.baslik, e.aciklama, e.konum_adi])))
        if aranan not in metin:
            return False
    return True


class InMemoryEventRepository:
    def __init__(self) -> None:
        self._events: dict[int, Event] = {}
        self._next_id = 1
        self._lock = Lock()

    def get(self, event_id: int) -> Event | None:
        return self._events.get(event_id)

    def list(self, filtre: EtkinlikFiltresi) -> list[Event]:
        return sorted((e for e in self._events.values() if _uyar(e, filtre)), key=lambda e: (e.baslangic, e.id))

    def add(self, event: Event) -> Event:
        with self._lock:
            stored = replace(event, id=self._next_id)
            self._events[stored.id] = stored
            self._next_id += 1
            return stored

    def update(self, event: Event) -> Event:
        if event.id not in self._events:
            raise KeyError(event.id)
        self._events[event.id] = event
        return event

    def delete(self, event_id: int) -> None:
        self._events.pop(event_id, None)


_repository = InMemoryEventRepository()


def get_event_repository() -> EventRepository:
    # UNI-37: .env içinde DATABASE_URL doluysa Supabase deposu, boşsa bellekteki depo kullanılır.
    from app.repositories.sql_depolar import get_sql_event_repository

    return get_sql_event_repository() or _repository
