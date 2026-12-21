"""Topluluk uç noktaları (UNI-53).

Topluluklar, rolü 'topluluk' olan kullanıcı hesaplarıdır. Onaylanmış toplulukları herkes görür;
onay bekleyen ve reddedilenleri yalnızca SKS görür. Topluluk başvurusunu onaylama/reddetme UNI-39 kapsamındadır.
"""

from collections import Counter
from dataclasses import replace
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Query, status

from app.api.deps import get_optional_user, require_roles
from app.api.routes.events import yanitla
from app.core.zaman import simdi, tr_kucuk
from app.models.user import OnayDurumu, Rol, User
from app.repositories.events import EtkinlikFiltresi, EventRepository, get_event_repository
from app.repositories.gorseller import DepolamaHatasi, GorselDeposu, get_topluluk_gorsel_deposu, gorsel_turu_bul
from app.repositories.users import UserRepository, get_user_repository
from app.schemas.community import ToplulukDetay, ToplulukGuncelle, ToplulukYaniti
from app.schemas.event import GorselYukle

router = APIRouter(prefix="/communities", tags=["communities"])


def _onayli_etkinlikler(events: EventRepository, topluluk_id: int):
    return events.list(EtkinlikFiltresi(topluluk_id=topluluk_id, onay_durumu=OnayDurumu.ONAYLANDI))


def _ozet(user: User, events: EventRepository) -> ToplulukYaniti:
    return ToplulukYaniti.from_user(user, len(_onayli_etkinlikler(events, user.id)))


def logo_dosyasini_sil(url: str | None, users: UserRepository, gorseller: GorselDeposu | None) -> None:
    """Artık kullanılmayan topluluk fotoğrafını Storage'dan siler.

    logo_url elle de yazılabildiği için bir topluluk başkasının fotoğraf adresini kaydetmiş olabilir;
    adresi kullanan başka topluluk varsa dosyaya dokunulmaz.
    """
    if url and gorseller and not any(t.logo_url == url for t in users.list(rol=Rol.TOPLULUK)):
        gorseller.sil(url)


@router.get("", response_model=list[ToplulukYaniti])
def list_communities(
    q: str | None = Query(default=None, max_length=100, description="Topluluk adında arama"),
    onay_durumu: OnayDurumu | None = Query(default=None, description="SKS boş bırakırsa her durumdakiler gelir; diğer kullanıcılar yalnızca onaylananları görür"),
    user: User | None = Depends(get_optional_user),
    users: UserRepository = Depends(get_user_repository),
    events: EventRepository = Depends(get_event_repository),
):
    sks = user is not None and user.rol == Rol.SKS
    if onay_durumu not in (None, OnayDurumu.ONAYLANDI) and not sks:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Onaylanmamış toplulukları yalnızca SKS listeleyebilir.")
    durum = onay_durumu if sks else OnayDurumu.ONAYLANDI
    topluluklar = users.list(rol=Rol.TOPLULUK, onay_durumu=durum)
    if q:
        topluluklar = [t for t in topluluklar if tr_kucuk(q) in tr_kucuk(t.ad)]
    topluluklar.sort(key=lambda t: tr_kucuk(t.ad))
    sayilar = Counter(e.topluluk_id for e in events.list(EtkinlikFiltresi(onay_durumu=OnayDurumu.ONAYLANDI)))
    return [ToplulukYaniti.from_user(t, sayilar[t.id]) for t in topluluklar]


@router.patch("/me", response_model=ToplulukYaniti)
def update_my_community(
    body: ToplulukGuncelle,
    user: User = Depends(require_roles(Rol.TOPLULUK)),
    users: UserRepository = Depends(get_user_repository),
    events: EventRepository = Depends(get_event_repository),
    gorseller: GorselDeposu | None = Depends(get_topluluk_gorsel_deposu),
):
    """Topluluğun kendi profilini (ad, açıklama, başvuru bağlantısı, logo adresi) günceller."""
    degisiklik = body.model_dump(exclude_unset=True)
    if "ad" in degisiklik and not degisiklik["ad"]:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Topluluk adı boş bırakılamaz.")
    yeni = users.update(replace(user, **degisiklik))
    if yeni.logo_url != user.logo_url:
        logo_dosyasini_sil(user.logo_url, users, gorseller)
    return _ozet(yeni, events)


@router.post("/me/image", response_model=ToplulukYaniti)
def upload_my_community_image(
    body: Annotated[GorselYukle, Form()],
    user: User = Depends(require_roles(Rol.TOPLULUK)),
    users: UserRepository = Depends(get_user_repository),
    events: EventRepository = Depends(get_event_repository),
    gorseller: GorselDeposu | None = Depends(get_topluluk_gorsel_deposu),
):
    """Topluluğun fotoğrafını yükler; önceki fotoğrafın yerine geçer (UNI-72). Adres logo_url alanındadır."""
    if user.onay_durumu != OnayDurumu.ONAYLANDI:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Fotoğraf yüklemek için topluluğunuzun onaylanması gerekir.")
    if gorseller is None:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Fotoğraf yükleme bu sunucuda ayarlanmamış.")
    icerik = body.gorsel.file.read()
    try:
        url = gorseller.yukle(icerik, gorsel_turu_bul(icerik))
    except DepolamaHatasi:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Fotoğraf yüklenemedi. Biraz sonra tekrar deneyin.")
    try:
        yeni = users.update(replace(user, logo_url=url))
    except Exception:
        gorseller.sil(url)  # topluluğa bağlanamayan dosya Storage'da kalmasın
        raise
    logo_dosyasini_sil(user.logo_url, users, gorseller)
    return _ozet(yeni, events)


@router.get("/{community_id}", response_model=ToplulukDetay)
def get_community(
    community_id: int,
    user: User | None = Depends(get_optional_user),
    users: UserRepository = Depends(get_user_repository),
    events: EventRepository = Depends(get_event_repository),
    an: datetime = Depends(simdi),
):
    """Topluluk profili ve onaylanmış etkinlikleri."""
    t = users.get_by_id(community_id)
    gorunur = t is not None and t.rol == Rol.TOPLULUK and (
        t.onay_durumu == OnayDurumu.ONAYLANDI or (user is not None and (user.rol == Rol.SKS or user.id == t.id))
    )
    if not gorunur:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topluluk bulunamadı.")
    etkinlikler = _onayli_etkinlikler(events, t.id)
    return ToplulukDetay(
        **ToplulukYaniti.from_user(t, len(etkinlikler)).model_dump(),
        etkinlikler=yanitla(etkinlikler, users, an, user, adlar={t.id: t.ad}),
    )
