"""SKS onay akışı, faaliyet özeti ve rapor uç noktaları (UNI-39).

Bu router'daki tüm uç noktalar yalnızca SKS rolüne açıktır.
UNI-27'den itibaren etkinlikler onay beklemeden yayına girer. SKS bir etkinliği yayından
kaldırabilir (reject, açıklamayla) ya da yeniden yayınlayabilir (approve); düzenleme ve silme
`PATCH/DELETE /events/{id}` ile yapılır.
"""

import csv
import io
from collections import Counter
from collections.abc import Iterable
from dataclasses import replace
from datetime import date, datetime, timedelta
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.api.deps import require_roles
from app.api.routes.communities import logo_dosyasini_sil
from app.api.routes.events import yanitla
from app.core.zaman import TR, simdi
from app.models.event import Event, Kategori, ZamanDurumu
from app.models.user import OnayDurumu, Rol, User
from app.repositories.belgeler import BelgeRepository, get_belge_repository
from app.repositories.events import EtkinlikFiltresi, EventRepository, get_event_repository
from app.repositories.gorseller import GorselDeposu, get_gorsel_deposu, get_topluluk_gorsel_deposu
from app.repositories.users import UserRepository, get_user_repository
from app.schemas.event import EtkinlikYaniti
from app.schemas.sks import KategoriSayisi, RetIstegi, SksOzeti, ToplulukBasvurusu, ToplulukFaaliyeti

router = APIRouter(prefix="/sks", tags=["sks"], dependencies=[Depends(require_roles(Rol.SKS))])

AKTIFLIK_SURESI = timedelta(days=90)


# --- Topluluk başvuruları ---

def _basvuru(t: User, etkinlik_sayisi: int, belge_adi: str | None) -> ToplulukBasvurusu:
    return ToplulukBasvurusu(
        id=t.id,
        ad=t.ad,
        eposta=t.eposta,
        aciklama=t.aciklama,
        basvuru_url=t.basvuru_url,
        belge_adi=belge_adi,
        onay_durumu=t.onay_durumu,
        red_aciklamasi=t.red_aciklamasi,
        basvuru_tarihi=t.olusturma.astimezone(TR),
        etkinlik_sayisi=etkinlik_sayisi,
    )


def _tek_basvuru(t: User, events: EventRepository, belgeler: BelgeRepository) -> ToplulukBasvurusu:
    return _basvuru(t, len(events.list(EtkinlikFiltresi(topluluk_id=t.id))), belgeler.adlar().get(t.id))


def _topluluk_getir(community_id: int, users: UserRepository) -> User:
    t = users.get_by_id(community_id)
    if t is None or t.rol != Rol.TOPLULUK:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topluluk bulunamadı.")
    return t


@router.get("/communities", response_model=list[ToplulukBasvurusu])
def list_applications(
    onay_durumu: OnayDurumu | None = Query(default=OnayDurumu.BEKLIYOR, description="Boş bırakılırsa varsayılan: bekliyor"),
    tumu: bool = Query(default=False, description="true ise onay_durumu dikkate alınmaz, bütün topluluklar gelir"),
    users: UserRepository = Depends(get_user_repository),
    events: EventRepository = Depends(get_event_repository),
    belgeler: BelgeRepository = Depends(get_belge_repository),
):
    """Topluluk başvuruları; en eski başvuru en üstte."""
    topluluklar = users.list(rol=Rol.TOPLULUK, onay_durumu=None if tumu else onay_durumu)
    sayilar = Counter(e.topluluk_id for e in events.list(EtkinlikFiltresi()))
    adlar = belgeler.adlar()
    return [_basvuru(t, sayilar[t.id], adlar.get(t.id)) for t in sorted(topluluklar, key=lambda t: t.olusturma)]


@router.get("/communities/{community_id}", response_model=ToplulukBasvurusu)
def get_application(
    community_id: int,
    users: UserRepository = Depends(get_user_repository),
    events: EventRepository = Depends(get_event_repository),
    belgeler: BelgeRepository = Depends(get_belge_repository),
):
    return _tek_basvuru(_topluluk_getir(community_id, users), events, belgeler)


@router.get(
    "/communities/{community_id}/document",
    response_class=Response,
    responses={200: {"content": {"application/pdf": {}, "image/jpeg": {}, "image/png": {}}, "description": "Belgenin kendisi"}},
)
def get_document(
    community_id: int,
    users: UserRepository = Depends(get_user_repository),
    belgeler: BelgeRepository = Depends(get_belge_repository),
):
    """Topluluğun başvururken yüklediği belge (UNI-59)."""
    belge = belgeler.getir(_topluluk_getir(community_id, users).id)
    if belge is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bu topluluğun yüklediği belge yok.")
    return Response(
        content=belge.icerik,
        media_type=belge.icerik_turu,
        headers={
            "Content-Disposition": f"inline; filename*=UTF-8''{quote(belge.dosya_adi)}",
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "no-store",
        },
    )


@router.post("/communities/{community_id}/approve", response_model=ToplulukBasvurusu)
def approve_community(
    community_id: int,
    users: UserRepository = Depends(get_user_repository),
    events: EventRepository = Depends(get_event_repository),
    belgeler: BelgeRepository = Depends(get_belge_repository),
):
    """Topluluk hesabını onaylar; topluluk giriş yapıp etkinlik oluşturabilir."""
    t = _topluluk_getir(community_id, users)
    if t.onay_durumu == OnayDurumu.ONAYLANDI:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Bu topluluk zaten onaylı.")
    return _tek_basvuru(users.update(replace(t, onay_durumu=OnayDurumu.ONAYLANDI, red_aciklamasi=None)), events, belgeler)


@router.post("/communities/{community_id}/reject", response_model=ToplulukBasvurusu)
def reject_community(
    community_id: int,
    body: RetIstegi,
    users: UserRepository = Depends(get_user_repository),
    events: EventRepository = Depends(get_event_repository),
    belgeler: BelgeRepository = Depends(get_belge_repository),
):
    """Topluluk başvurusunu reddeder. Açıklama, topluluk giriş yapmaya çalıştığında gösterilir."""
    t = _topluluk_getir(community_id, users)
    if t.onay_durumu == OnayDurumu.REDDEDILDI:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Bu topluluk zaten reddedilmiş.")
    return _tek_basvuru(users.update(replace(t, onay_durumu=OnayDurumu.REDDEDILDI, red_aciklamasi=body.aciklama)), events, belgeler)


@router.delete("/communities/{community_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_community(
    community_id: int,
    users: UserRepository = Depends(get_user_repository),
    events: EventRepository = Depends(get_event_repository),
    belgeler: BelgeRepository = Depends(get_belge_repository),
    gorseller: GorselDeposu | None = Depends(get_gorsel_deposu),
    topluluk_gorselleri: GorselDeposu | None = Depends(get_topluluk_gorsel_deposu),
):
    """Topluluk hesabını ve bütün etkinliklerini kalıcı olarak siler (UNI-57)."""
    t = _topluluk_getir(community_id, users)
    etkinlikler = events.list(EtkinlikFiltresi(topluluk_id=t.id))
    users.delete(t.id)
    # Supabase'de etkinlikler ve belge toplulukla birlikte silinmiştir (CASCADE); bellekteki depoda burada silinir.
    belgeler.sil(t.id)
    for e in events.list(EtkinlikFiltresi(topluluk_id=t.id)):
        events.delete(e.id)
    if gorseller:
        for e in etkinlikler:
            gorseller.sil(e.gorsel_url)
    logo_dosyasini_sil(t.logo_url, users, topluluk_gorselleri)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# --- Etkinlik onayı ---

def _etkinlik_getir(event_id: int, events: EventRepository) -> Event:
    e = events.get(event_id)
    if e is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Etkinlik bulunamadı.")
    return e


@router.post("/events/{event_id}/approve", response_model=EtkinlikYaniti)
def approve_event(
    event_id: int,
    events: EventRepository = Depends(get_event_repository),
    users: UserRepository = Depends(get_user_repository),
    an: datetime = Depends(simdi),
):
    """Yayından kaldırılmış (ya da eski, onay bekleyen) etkinliği yeniden yayına alır."""
    e = _etkinlik_getir(event_id, events)
    if e.onay_durumu == OnayDurumu.ONAYLANDI:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Bu etkinlik zaten yayında.")
    if e.zaman_durumu(an) == ZamanDurumu.TAMAMLANDI:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Tamamlanmış etkinlik yeniden yayınlanamaz.")
    return yanitla([events.update(replace(e, onay_durumu=OnayDurumu.ONAYLANDI, red_aciklamasi=None))], users, an, yonetici=True)[0]


@router.post("/events/{event_id}/reject", response_model=EtkinlikYaniti)
def reject_event(
    event_id: int,
    body: RetIstegi,
    events: EventRepository = Depends(get_event_repository),
    users: UserRepository = Depends(get_user_repository),
    an: datetime = Depends(simdi),
):
    """Etkinliği yayından kaldırır. Açıklama topluluğun etkinlik listesinde görünür."""
    e = _etkinlik_getir(event_id, events)
    if e.onay_durumu == OnayDurumu.REDDEDILDI:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Bu etkinlik zaten yayından kaldırılmış.")
    return yanitla([events.update(replace(e, onay_durumu=OnayDurumu.REDDEDILDI, red_aciklamasi=body.aciklama))], users, an, yonetici=True)[0]


# --- Özet ve rapor ---

def _faaliyet(t: User, etkinlikler: list[Event], an: datetime) -> ToplulukFaaliyeti:
    onayli = [e for e in etkinlikler if e.onay_durumu == OnayDurumu.ONAYLANDI]
    yaklasan = [e for e in onayli if e.zaman_durumu(an) != ZamanDurumu.TAMAMLANDI]
    son = max((e.baslangic for e in onayli), default=None)
    return ToplulukFaaliyeti(
        id=t.id,
        ad=t.ad,
        onay_durumu=t.onay_durumu,
        toplam_etkinlik=len(etkinlikler),
        onayli_etkinlik=len(onayli),
        bekleyen_etkinlik=sum(e.onay_durumu == OnayDurumu.BEKLIYOR for e in etkinlikler),
        yaklasan_etkinlik=len(yaklasan),
        son_etkinlik=son.astimezone(TR) if son else None,
        aktif=bool(yaklasan) or any(e.bitis_zamani >= an - AKTIFLIK_SURESI for e in onayli),
    )


def _faaliyetler(topluluklar: list[User], etkinlikler: list[Event], an: datetime) -> list[ToplulukFaaliyeti]:
    """En çok etkinliği olan topluluk en üstte."""
    liste = [_faaliyet(t, [e for e in etkinlikler if e.topluluk_id == t.id], an) for t in topluluklar]
    return sorted(liste, key=lambda f: (-f.onayli_etkinlik, f.ad))


@router.get("/summary", response_model=SksOzeti)
def summary(
    users: UserRepository = Depends(get_user_repository),
    events: EventRepository = Depends(get_event_repository),
    an: datetime = Depends(simdi),
):
    """SKS paneli ana ekranı için sayılar ve toplulukların faaliyet durumu."""
    tum = events.list(EtkinlikFiltresi())
    topluluklar = users.list(rol=Rol.TOPLULUK)
    onayli_etkinlikler = [e for e in tum if e.onay_durumu == OnayDurumu.ONAYLANDI]
    kategoriler = Counter(Kategori(e.kategori) for e in onayli_etkinlikler)
    return SksOzeti(
        bekleyen_topluluk=sum(t.onay_durumu == OnayDurumu.BEKLIYOR for t in topluluklar),
        bekleyen_etkinlik=sum(e.onay_durumu == OnayDurumu.BEKLIYOR for e in tum),
        onayli_topluluk=sum(t.onay_durumu == OnayDurumu.ONAYLANDI for t in topluluklar),
        onayli_etkinlik=len(onayli_etkinlikler),
        yaklasan_etkinlik=sum(e.zaman_durumu(an) == ZamanDurumu.YAKLASAN for e in onayli_etkinlikler),
        reddedilen_etkinlik=sum(e.onay_durumu == OnayDurumu.REDDEDILDI for e in tum),
        kategoriler=[
            KategoriSayisi(kategori=k, etkinlik_sayisi=kategoriler[k])
            for k in sorted(Kategori, key=lambda k: (-kategoriler[k], k.value))
        ],
        topluluklar=_faaliyetler(topluluklar, tum, an),
    )


_RAPOR_SUTUNLARI = ["No", "Başlık", "Kategori", "Topluluk", "Başlangıç", "Bitiş", "Konum", "Durum", "Yayın durumu", "Kaldırma açıklaması", "Başvurular"]
_ONAY_ADLARI = {OnayDurumu.BEKLIYOR: "Onay bekliyor", OnayDurumu.ONAYLANDI: "Yayında", OnayDurumu.REDDEDILDI: "Yayından kaldırıldı"}


_FAALIYET_SUTUNLARI = ["Topluluk", "Yayındaki etkinlik", "Yaklaşan", "Son etkinlik", "Faaliyet"]
_CSV_YANITI = {200: {"content": {"text/csv": {}}, "description": "Excel'de açılabilen CSV dosyası"}}


def _hucre(deger):
    """Topluluğun yazdığı "=..." gibi metinler Excel'de formül olarak çalışmasın diye başına ' konur."""
    return "'" + deger if isinstance(deger, str) and deger.startswith(("=", "+", "-", "@", "\t", "\r")) else deger


def _csv_yaniti(ad: str, an: datetime, sutunlar: list[str], satirlar: Iterable[list]) -> Response:
    """Türkçe Excel'de doğru açılması için ';' ayırıcı ve UTF-8 BOM kullanılır."""
    tablo = io.StringIO()
    yazici = csv.writer(tablo, delimiter=";", lineterminator="\r\n")
    yazici.writerow(sutunlar)
    yazici.writerows([_hucre(d) for d in satir] for satir in satirlar)
    return Response(
        content="\ufeff" + tablo.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{ad}-{an:%Y-%m-%d}.csv"'},
    )


@router.get("/reports/events.csv", response_class=Response, responses=_CSV_YANITI)
def events_report(
    baslangic: date | None = Query(default=None, description="Bu tarihte ya da sonrasında başlayanlar"),
    bitis: date | None = Query(default=None, description="Bu tarihte ya da öncesinde başlayanlar"),
    onay_durumu: OnayDurumu | None = None,
    topluluk_id: int | None = None,
    users: UserRepository = Depends(get_user_repository),
    events: EventRepository = Depends(get_event_repository),
    an: datetime = Depends(simdi),
):
    """Etkinlikleri CSV olarak indirir."""
    if baslangic and bitis and bitis < baslangic:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Bitiş tarihi başlangıç tarihinden önce olamaz.")
    secilen = [
        e for e in events.list(EtkinlikFiltresi(tarihten_itibaren=baslangic, onay_durumu=onay_durumu, topluluk_id=topluluk_id))
        if bitis is None or e.baslangic.date() <= bitis
    ]
    return _csv_yaniti("etkinlik-raporu", an, _RAPOR_SUTUNLARI, (
        [
            y.id, y.baslik, y.kategori.value, y.topluluk,
            y.baslangic.strftime("%d.%m.%Y %H:%M"), y.bitis.strftime("%d.%m.%Y %H:%M"),
            y.konum_adi, y.durum.value, _ONAY_ADLARI[y.onay_durumu], y.red_aciklamasi or "",
            "Açık" if y.basvuru_acik else "Kontenjan doldu",
        ]
        for y in yanitla(secilen, users, an)
    ))


@router.get("/reports/communities.csv", response_class=Response, responses=_CSV_YANITI)
def communities_report(
    users: UserRepository = Depends(get_user_repository),
    events: EventRepository = Depends(get_event_repository),
    an: datetime = Depends(simdi),
):
    """Onaylı toplulukların faaliyet durumunu CSV olarak indirir (panelde görünen tablo)."""
    topluluklar = users.list(rol=Rol.TOPLULUK, onay_durumu=OnayDurumu.ONAYLANDI)
    return _csv_yaniti("topluluk-faaliyet-raporu", an, _FAALIYET_SUTUNLARI, (
        [
            f.ad, f.onayli_etkinlik, f.yaklasan_etkinlik,
            f.son_etkinlik.strftime("%d.%m.%Y") if f.son_etkinlik else "",
            "Aktif" if f.aktif else "Pasif",
        ]
        for f in _faaliyetler(topluluklar, events.list(EtkinlikFiltresi()), an)
    ))
