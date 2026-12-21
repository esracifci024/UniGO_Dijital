"""Kullanıcı deposu.

Uç noktalar kullanıcılara yalnızca bu arayüz üzerinden erişir. Şu an veriler bellekte
tutulur ve sunucu yeniden başlayınca silinir. UNI-37 tamamlanınca aynı metotlara sahip
bir SQLAlchemy deposu yazılıp `get_user_repository` onu döndürecek; uç noktalar değişmeyecek.
"""

from collections.abc import Iterable
from dataclasses import replace
from threading import Lock
from typing import Protocol

from app.models.user import OnayDurumu, Rol, User


class UserRepository(Protocol):
    def get_by_id(self, user_id: int) -> User | None: ...

    def get_by_email(self, eposta: str) -> User | None: ...

    def add(self, user: User) -> User: ...

    def list(self, rol: Rol | None = None, onay_durumu: OnayDurumu | None = None) -> list[User]:
        """Verilen rol ve onay durumundaki kullanıcıları id sırasıyla döndürür."""
        ...

    def adlar(self, idler: Iterable[int]) -> dict[int, str]:
        """Kullanıcı numarası -> ad. Listelerde her satır için ayrı sorgu yapmamak için."""
        ...

    def update(self, user: User) -> User: ...

    def delete(self, user_id: int) -> None: ...


class InMemoryUserRepository:
    def __init__(self) -> None:
        self._users: dict[int, User] = {}
        self._next_id = 1
        self._lock = Lock()

    def get_by_id(self, user_id: int) -> User | None:
        return self._users.get(user_id)

    def get_by_email(self, eposta: str) -> User | None:
        eposta = eposta.lower()
        return next((u for u in self._users.values() if u.eposta == eposta), None)

    def add(self, user: User) -> User:
        with self._lock:
            if self.get_by_email(user.eposta):
                raise ValueError("Bu e-posta adresiyle kayıtlı bir hesap var.")
            stored = replace(user, id=self._next_id, eposta=user.eposta.lower())
            self._users[stored.id] = stored
            self._next_id += 1
            return stored

    def list(self, rol: Rol | None = None, onay_durumu: OnayDurumu | None = None) -> list[User]:
        return [
            u for _, u in sorted(self._users.items())
            if (rol is None or u.rol == rol) and (onay_durumu is None or u.onay_durumu == onay_durumu)
        ]

    def adlar(self, idler: Iterable[int]) -> dict[int, str]:
        return {i: self._users[i].ad for i in idler if i in self._users}

    def update(self, user: User) -> User:
        if user.id not in self._users:
            raise KeyError(user.id)
        self._users[user.id] = user
        return user

    def delete(self, user_id: int) -> None:
        self._users.pop(user_id, None)


_repository = InMemoryUserRepository()


def get_user_repository() -> UserRepository:
    # UNI-37: .env içinde DATABASE_URL doluysa Supabase deposu, boşsa bellekteki depo kullanılır.
    from app.repositories.sql_depolar import get_sql_user_repository

    return get_sql_user_repository() or _repository
