"""Etkinlik uç noktaları (UNI-53).

Kurallar (UNI-27'de güncellendi):
- Etkinliği yalnızca onaylı topluluk hesabı oluşturur; etkinlik eklendiği anda yayına girer.
- Yayındaki (onaylandi) etkinlikleri herkes, giriş yapmamış ziyaretçi dahil, görür.
- SKS'nin yayından kaldırdığı (reddedildi) etkinliği yalnızca sahibi topluluk ve SKS görür.
- Etkinliği sahibi topluluk ya da SKS düzenler ve siler; düzenleme onay durumunu değiştirmez.
- Topluluk tamamlanmış etkinliği düzenleyemez; SKS kayıt düzeltmek için düzenleyebilir.
- Başvurular kapalıysa (basvuru_acik=false) katılım formu bağlantısı yalnızca sahibine ve SKS'ye gösterilir.
SKS'nin yayından kaldırma/yeniden yayınlama uç noktaları routes/sks.py içindedir.
"""

from dataclasses import replace
from datetime import date, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Query, Response, status

from app.api.deps import get_optional_user, require_roles
from app.core.zaman import simdi
from app.models.event import Event, Kategori, ZamanDurumu
from app.models.user import OnayDurumu, Rol, User
from app.repositories.events import EtkinlikFiltresi, EventRepository, get_event_repository
from app.repositories.gorseller import DepolamaHatasi, GorselDeposu, get_gorsel_deposu, gorsel_turu_bul
from app.repositories.takvim import TakvimRepository, get_takvim_repository
from app.repositories.users import UserRepository, get_user_repository
from app.schemas.event import BITIS_KURALI, KOORDINAT_KURALI, EtkinlikGuncelle, EtkinlikOlustur, EtkinlikYaniti, GorselYukle, TakvimKaydiYaniti

router = APIRouter(prefix="/events", tags=["events"])

_BULUNAMADI = "Etkinlik bulunamadı."


def _yonetebilir_mi(e: Event, user: User | None) -> bool:
    return user is not None and (user.rol == Rol.SKS or (user.rol == Rol.TOPLULUK and user.id == e.topluluk_id))


def yanitla(
    events: list[Event], users: UserRepository, an: datetime, user: User | None = None, *,
    yonetici: bool = False, adlar: dict[int, str] | None = None,
) -> list[EtkinlikYaniti]:
    """yonetici=True: SKS uç noktaları gibi, isteği yapanın tüm etkinlikleri yönettiği bilinen yerler.
    adlar: topluluk adları önceden okunduysa verilir, verilmezse tek sorguda okunur."""
    if adlar is None:
        adlar = users.adlar({e.topluluk_id for e in events})
    return [
        EtkinlikYaniti.from_event(
            e, adlar.get(e.topluluk_id, "Bilinmeyen topluluk"), an, yonetici=yonetici or _yonetebilir_mi(e, user)
        )
        for e in events
    ]


def _gorebilir_mi(e: Event, user: User | None) -> bool:
    return e.onay_durumu == OnayDurumu.ONAYLANDI or _yonetebilir_mi(e, user)


def _etkinlik_getir(event_id: int, repo: EventRepository, user: User | None) -> Event:
    e = repo.get(event_id)
    if e is None or not _gorebilir_mi(e, user):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=_BULUNAMADI)
    return e


def _herkese_acik_etkinlik(event_id: int, repo: EventRepository, users: UserRepository, user: User | None) -> tuple[Event, dict[int, str]]:
    """Etkinlik ve topluluğunun adı. Topluluğunun onayı geri alınmış etkinliği yalnızca sahibi ve SKS görür."""
    e = _etkinlik_getir(event_id, repo, user)
    topluluk = users.get_by_id(e.topluluk_id)
    if not _yonetebilir_mi(e, user) and (topluluk is None or topluluk.onay_durumu != OnayDurumu.ONAYLANDI):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=_BULUNAMADI)
    return e, {topluluk.id: topluluk.ad} if topluluk else {}


def onayli_topluluklarinkiler(events: list[Event], users: UserRepository) -> tuple[list[Event], dict[int, str]]:
    """Onayı geri alınan ya da reddedilen toplulukların etkinlikleri herkese açık listede görünmez.
    Kalan etkinlikleri ve onaylı toplulukların adlarını döndürür."""
    onayli = {t.id: t.ad for t in users.list(rol=Rol.TOPLULUK, onay_durumu=OnayDurumu.ONAYLANDI)}
    return [e for e in events if e.topluluk_id in onayli], onayli


def _onay_kontrolu(user: User) -> User:
    if user.rol == Rol.TOPLULUK and user.onay_durumu != OnayDurumu.ONAYLANDI:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Topluluk hesabınız SKS onayı olmadan etkinlik yönetemez.")
    return user


def _onayli_topluluk(user: User = Depends(require_roles(Rol.TOPLULUK))) -> User:
    return _onay_kontrolu(user)


def _onayli_topluluk_ya_da_sks(user: User = Depends(require_roles(Rol.TOPLULUK, Rol.SKS))) -> User:
    return _onay_kontrolu(user)


@router.get("", response_model=list[EtkinlikYaniti])
def list_events(
    kategori: Kategori | None = None,
    durum: ZamanDurumu | None = Query(default=None, description="yaklaşan, devam ediyor, tamamlandı"),
    tarih: date | None = Query(default=None, description="Bu tarihte ya da sonrasında başlayanlar (YYYY-AA-GG)"),
    konum: str | None = Query(default=None, max_length=100, description="Konum adında geçen metin, ör. Tınaztepe"),
    q: str | None = Query(default=None, max_length=100, description="Başlık, açıklama ya da konumda arama"),
    topluluk_id: int | None = None,
    onay_durumu: OnayDurumu | None = Query(default=None, description="SKS boş bırakırsa her durumdakiler gelir; diğer kullanıcılar yalnızca onaylananları görür"),
    user: User | None = Depends(get_optional_user),
    repo: EventRepository = Depends(get_event_repository),
    users: UserRepository = Depends(get_user_repository),
    an: datetime = Depends(simdi),
):
    """Etkinlikleri başlangıç saatine göre listeler. Ziyaretçiler yalnızca onaylanmış etkinlikleri görür."""
    sks = user is not None and user.rol == Rol.SKS
    if onay_durumu not in (None, OnayDurumu.ONAYLANDI) and not sks:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Onaylanmamış etkinlikleri yalnızca SKS listeleyebilir.")
    filtre = EtkinlikFiltresi(
        kategori=kategori,
        tarihten_itibaren=tarih,
        konum=konum or None,
        arama=q or None,
        topluluk_id=topluluk_id,
        onay_durumu=onay_durumu if sks else OnayDurumu.ONAYLANDI,
    )
    events = repo.list(filtre)
    adlar = None
    if not sks:
        events, adlar = onayli_topluluklarinkiler(events, users)
    if durum:
        events = [e for e in events if e.zaman_durumu(an) == durum]
    return yanitla(events, users, an, user, adlar=adlar)


@router.get("/mine", response_model=list[EtkinlikYaniti])
def my_events(
    user: User = Depends(require_roles(Rol.TOPLULUK)),
    repo: EventRepository = Depends(get_event_repository),
    users: UserRepository = Depends(get_user_repository),
    an: datetime = Depends(simdi),
):
    """Topluluğun kendi etkinlikleri; SKS'nin yayından kaldırdıkları dahil."""
    return yanitla(repo.list(EtkinlikFiltresi(topluluk_id=user.id)), users, an, user, adlar={user.id: user.ad})


@router.get("/{event_id}", response_model=EtkinlikYaniti)
def get_event(
    event_id: int,
    user: User | None = Depends(get_optional_user),
    repo: EventRepository = Depends(get_event_repository),
    users: UserRepository = Depends(get_user_repository),
    an: datetime = Depends(simdi),
):
    e, adlar = _herkese_acik_etkinlik(event_id, repo, users, user)
    return yanitla([e], users, an, user, adlar=adlar)[0]


# --- Takvime kaydetme (UNI-64) ---

@router.post(
    "/{event_id}/save",
    response_model=TakvimKaydiYaniti,
    status_code=status.HTTP_201_CREATED,
    responses={200: {"model": TakvimKaydiYaniti, "description": "Etkinlik zaten takvimde kayıtlı"}},
)
def save_event(
    event_id: int,
    response: Response,
    user: User = Depends(require_roles(Rol.OGRENCI)),
    repo: EventRepository = Depends(get_event_repository),
    users: UserRepository = Depends(get_user_repository),
    takvim: TakvimRepository = Depends(get_takvim_repository),
):
    """Etkinliği öğrencinin takvimine kaydeder."""
    _herkese_acik_etkinlik(event_id, repo, users, user)
    try:
        yeni = takvim.ekle(user.id, event_id)
    except KeyError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=_BULUNAMADI)
    if not yeni:
        response.status_code = status.HTTP_200_OK
    return TakvimKaydiYaniti(
        etkinlik_id=event_id, yeni_kayit=yeni, mesaj="Takvime kaydedildi." if yeni else "Bu etkinlik zaten takviminde kayıtlı."
    )


@router.delete("/{event_id}/save", status_code=status.HTTP_204_NO_CONTENT)
def unsave_event(
    event_id: int,
    user: User = Depends(require_roles(Rol.OGRENCI)),
    takvim: TakvimRepository = Depends(get_takvim_repository),
):
    """Etkinliği takvimden çıkarır. Kayıt yoksa da 204 döner."""
    takvim.sil(user.id, event_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("", response_model=EtkinlikYaniti, status_code=status.HTTP_201_CREATED)
def create_event(
    body: EtkinlikOlustur,
    user: User = Depends(_onayli_topluluk),
    repo: EventRepository = Depends(get_event_repository),
    users: UserRepository = Depends(get_user_repository),
    an: datetime = Depends(simdi),
):
    """Yeni etkinlik oluşturur; etkinlik hemen yayına girer."""
    if body.baslangic < an:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Etkinlik başlangıcı geçmiş bir zaman olamaz.")
    e = repo.add(Event(**body.model_dump(), topluluk_id=user.id, onay_durumu=OnayDurumu.ONAYLANDI))
    return yanitla([e], users, an, user)[0]


def _duzenlenecek_etkinlik(event_id: int, repo: EventRepository, user: User, an: datetime) -> Event:
    """Topluluk yalnızca kendi tamamlanmamış etkinliğini, SKS her etkinliği düzenler."""
    e = _etkinlik_getir(event_id, repo, user)
    sks = user.rol == Rol.SKS
    if not sks and e.topluluk_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Yalnızca kendi etkinliklerinizi düzenleyebilirsiniz.")
    if not sks and e.zaman_durumu(an) == ZamanDurumu.TAMAMLANDI:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Tamamlanmış etkinlik düzenlenemez.")
    return e


@router.patch("/{event_id}", response_model=EtkinlikYaniti)
def update_event(
    event_id: int,
    body: EtkinlikGuncelle,
    user: User = Depends(_onayli_topluluk_ya_da_sks),
    repo: EventRepository = Depends(get_event_repository),
    users: UserRepository = Depends(get_user_repository),
    an: datetime = Depends(simdi),
):
    """Yalnızca gönderilen alanları değiştirir. Sahibi topluluk ya da SKS düzenler; onay durumu değişmez."""
    e = _duzenlenecek_etkinlik(event_id, repo, user, an)
    sks = user.rol == Rol.SKS

    degisiklik = body.model_dump(exclude_unset=True)
    for zorunlu in ("baslik", "kategori", "baslangic", "konum_adi", "katilim_onayi_gerekli", "basvuru_acik"):
        if zorunlu in degisiklik and degisiklik[zorunlu] is None:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Zorunlu alanlar boş bırakılamaz.")
    if not degisiklik:
        return yanitla([e], users, an, user)[0]

    # Kopya üzerinde çalışılır; doğrulama başarısız olursa kayıtlı etkinlik değişmez.
    yeni = replace(e, **degisiklik)
    if yeni.bitis and yeni.bitis <= yeni.baslangic:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=BITIS_KURALI)
    if (yeni.enlem is None) != (yeni.boylam is None):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=KOORDINAT_KURALI)
    if not sks and "baslangic" in degisiklik and yeni.baslangic < an:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Etkinlik başlangıcı geçmiş bir zaman olamaz.")
    return yanitla([repo.update(yeni)], users, an, user)[0]


@router.post("/{event_id}/image", response_model=EtkinlikYaniti)
def upload_event_image(
    event_id: int,
    body: Annotated[GorselYukle, Form()],
    user: User = Depends(_onayli_topluluk_ya_da_sks),
    repo: EventRepository = Depends(get_event_repository),
    users: UserRepository = Depends(get_user_repository),
    gorseller: GorselDeposu | None = Depends(get_gorsel_deposu),
    an: datetime = Depends(simdi),
):
    """Etkinliğin fotoğrafını yükler; önceki fotoğrafın yerine geçer (UNI-70). Güncel etkinliği döndürür."""
    e = _duzenlenecek_etkinlik(event_id, repo, user, an)
    if gorseller is None:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Fotoğraf yükleme bu sunucuda ayarlanmamış.")
    icerik = body.gorsel.file.read()
    try:
        url = gorseller.yukle(icerik, gorsel_turu_bul(icerik))
    except DepolamaHatasi:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Fotoğraf yüklenemedi. Biraz sonra tekrar deneyin.")
    try:
        yeni = repo.update(replace(e, gorsel_url=url))
    except Exception:
        gorseller.sil(url)  # etkinliğe bağlanamayan dosya Storage'da kalmasın
        raise
    gorseller.sil(e.gorsel_url)
    return yanitla([yeni], users, an, user)[0]


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    user: User = Depends(require_roles(Rol.TOPLULUK, Rol.SKS)),
    repo: EventRepository = Depends(get_event_repository),
    gorseller: GorselDeposu | None = Depends(get_gorsel_deposu),
):
    e = _etkinlik_getir(event_id, repo, user)
    if user.rol == Rol.TOPLULUK and e.topluluk_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Yalnızca kendi etkinliklerinizi silebilirsiniz.")
    repo.delete(event_id)
    if gorseller:
        gorseller.sil(e.gorsel_url)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
