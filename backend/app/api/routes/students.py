"""Öğrencinin kendi verilerine ait uç noktalar (UNI-64, UNI-66). Yalnızca öğrenci hesabına açıktır."""

from dataclasses import replace
from datetime import datetime

from fastapi import APIRouter, Depends

from app.api.deps import require_roles
from app.api.routes.events import onayli_topluluklarinkiler, yanitla
from app.core.zaman import simdi
from app.models.user import OnayDurumu, Rol, User
from app.repositories.events import EtkinlikFiltresi, EventRepository, get_event_repository
from app.repositories.takvim import TakvimRepository, get_takvim_repository
from app.repositories.users import UserRepository, get_user_repository
from app.schemas.auth import KullaniciYaniti, OgrenciGuncelle
from app.schemas.event import EtkinlikYaniti

router = APIRouter(prefix="/students", tags=["students"])


@router.patch("/me", response_model=KullaniciYaniti)
def update_my_profile(
    body: OgrenciGuncelle,
    user: User = Depends(require_roles(Rol.OGRENCI)),
    users: UserRepository = Depends(get_user_repository),
):
    """Öğrencinin adını, bölümünü, sınıfını ve ilgi alanlarını günceller. Güncel hali GET /auth/me ile okunur."""
    return KullaniciYaniti.from_user(users.update(replace(user, **body.model_dump(exclude_unset=True))))


@router.get("/me/calendar", response_model=list[EtkinlikYaniti])
def my_calendar(
    user: User = Depends(require_roles(Rol.OGRENCI)),
    takvim: TakvimRepository = Depends(get_takvim_repository),
    events: EventRepository = Depends(get_event_repository),
    users: UserRepository = Depends(get_user_repository),
    an: datetime = Depends(simdi),
):
    """Öğrencinin takvimine kaydettiği etkinlikler, başlangıç saatine göre. Yayından kaldırılanlar görünmez."""
    kayitli = takvim.etkinlik_idleri(user.id)
    if not kayitli:
        return []
    yayindakiler = [e for e in events.list(EtkinlikFiltresi(onay_durumu=OnayDurumu.ONAYLANDI)) if e.id in kayitli]
    gorunenler, adlar = onayli_topluluklarinkiler(yayindakiler, users)
    return yanitla(gorunenler, users, an, user, adlar=adlar)
