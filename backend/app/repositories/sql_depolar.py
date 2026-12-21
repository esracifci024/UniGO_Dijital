"""Supabase (PostgreSQL) depoları (UNI-37).

InMemoryUserRepository ve InMemoryEventRepository ile aynı metotlara sahiptir, bu yüzden
uç noktalar hangisinin kullanıldığını bilmez. .env içinde DATABASE_URL doluysa
get_user_repository / get_event_repository bu depoları döndürür.
"""

from __future__ import annotations

from collections.abc import Iterable
from functools import lru_cache

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.core.zaman import tr_saati
from app.db.baglanti import get_read_session_factory, get_session_factory
from app.db.tablolar import BelgeSatiri, EtkinlikSatiri, KullaniciSatiri, TakvimSatiri
from app.models.belge import Belge
from app.models.event import Event, Kategori
from app.models.user import OnayDurumu, Rol, Sinif, User
from app.repositories.events import EtkinlikFiltresi, _uyar

_AYNI_EPOSTA = "Bu e-posta adresiyle kayıtlı bir hesap var."


# --- Satır <-> dataclass çevirileri -------------------------------------------------
# kullanicilar.sinif sütunu sayı tutar: Hazırlık 0, 1-6. sınıf 1-6, Yüksek Lisans 7. Sayılar bu dosyanın dışına çıkmaz.
_SINIFLAR = list(Sinif)


def _kullaniciya_cevir(s: KullaniciSatiri) -> User:
    return User(
        id=s.id,
        eposta=s.eposta,
        sifre_hash=s.sifre_hash,
        rol=Rol(s.rol),
        ad=s.ad,
        onay_durumu=OnayDurumu(s.onay_durumu),
        bolum=s.bolum,
        sinif=_SINIFLAR[s.sinif] if s.sinif is not None else None,
        ilgi_alanlari=list(s.ilgi_alanlari or []),
        aciklama=s.aciklama,
        red_aciklamasi=s.red_aciklamasi,
        basvuru_url=s.basvuru_url,
        logo_url=s.logo_url,
        olusturma=s.olusturma,
    )


def _kullanici_satirina_yaz(u: User, s: KullaniciSatiri) -> None:
    s.eposta = u.eposta
    s.sifre_hash = u.sifre_hash
    s.rol = Rol(u.rol).value
    s.ad = u.ad
    s.onay_durumu = OnayDurumu(u.onay_durumu).value
    s.bolum = u.bolum
    s.sinif = _SINIFLAR.index(Sinif(u.sinif)) if u.sinif is not None else None
    s.ilgi_alanlari = list(u.ilgi_alanlari)
    s.aciklama = u.aciklama
    s.red_aciklamasi = u.red_aciklamasi
    s.basvuru_url = u.basvuru_url
    s.logo_url = u.logo_url
    s.olusturma = u.olusturma


def _etkinlige_cevir(s: EtkinlikSatiri) -> Event:
    # Veritabanı saatleri UTC döndürür; uygulama Türkiye saatiyle çalıştığı için çeviriyoruz.
    return Event(
        id=s.id,
        topluluk_id=s.topluluk_id,
        baslik=s.baslik,
        kategori=Kategori(s.kategori),
        aciklama=s.aciklama,
        baslangic=tr_saati(s.baslangic),
        bitis=tr_saati(s.bitis) if s.bitis else None,
        konum_adi=s.konum_adi,
        enlem=s.enlem,
        boylam=s.boylam,
        katilim_formu_url=s.katilim_formu_url,
        katilim_onayi_gerekli=s.katilim_onayi_gerekli,
        basvuru_acik=s.basvuru_acik,
        gorsel_url=s.gorsel_url,
        onay_durumu=OnayDurumu(s.onay_durumu),
        red_aciklamasi=s.red_aciklamasi,
        olusturma=tr_saati(s.olusturma),
    )


def _etkinlik_satirina_yaz(e: Event, s: EtkinlikSatiri) -> None:
    s.topluluk_id = e.topluluk_id
    s.baslik = e.baslik
    s.kategori = Kategori(e.kategori).value
    s.aciklama = e.aciklama
    s.baslangic = tr_saati(e.baslangic)
    s.bitis = tr_saati(e.bitis) if e.bitis else None
    s.konum_adi = e.konum_adi
    s.enlem = e.enlem
    s.boylam = e.boylam
    s.katilim_formu_url = e.katilim_formu_url
    s.katilim_onayi_gerekli = e.katilim_onayi_gerekli
    s.basvuru_acik = e.basvuru_acik
    s.gorsel_url = e.gorsel_url
    s.onay_durumu = OnayDurumu(e.onay_durumu).value
    s.red_aciklamasi = e.red_aciklamasi
    s.olusturma = tr_saati(e.olusturma)


# --- Depolar ------------------------------------------------------------------------

class SqlUserRepository:
    def __init__(self, oturum_fabrikasi: sessionmaker[Session], okuma_fabrikasi: sessionmaker[Session] | None = None) -> None:
        self._oturum = oturum_fabrikasi
        self._okuma = okuma_fabrikasi or oturum_fabrikasi  # yalnızca okuyan metotlar kullanır

    def get_by_id(self, user_id: int) -> User | None:
        with self._okuma() as s:
            satir = s.get(KullaniciSatiri, user_id)
            return _kullaniciya_cevir(satir) if satir else None

    def get_by_email(self, eposta: str) -> User | None:
        with self._okuma() as s:
            satir = s.scalar(select(KullaniciSatiri).where(KullaniciSatiri.eposta == eposta.lower()))
            return _kullaniciya_cevir(satir) if satir else None

    def add(self, user: User) -> User:
        with self._oturum() as s:
            eposta = user.eposta.lower()
            if s.scalar(select(KullaniciSatiri.id).where(KullaniciSatiri.eposta == eposta)) is not None:
                raise ValueError(_AYNI_EPOSTA)
            satir = KullaniciSatiri()
            _kullanici_satirina_yaz(user, satir)
            satir.eposta = eposta
            s.add(satir)
            try:
                s.commit()
            except IntegrityError:  # aynı anda iki kayıt gelirse veritabanının unique kuralı yakalar
                s.rollback()
                raise ValueError(_AYNI_EPOSTA)
            return _kullaniciya_cevir(satir)

    def list(self, rol: Rol | None = None, onay_durumu: OnayDurumu | None = None) -> list[User]:
        sorgu = select(KullaniciSatiri).order_by(KullaniciSatiri.id)
        if rol is not None:
            sorgu = sorgu.where(KullaniciSatiri.rol == Rol(rol).value)
        if onay_durumu is not None:
            sorgu = sorgu.where(KullaniciSatiri.onay_durumu == OnayDurumu(onay_durumu).value)
        with self._okuma() as s:
            return [_kullaniciya_cevir(satir) for satir in s.scalars(sorgu)]

    def adlar(self, idler: Iterable[int]) -> dict[int, str]:
        idler = set(idler)
        if not idler:
            return {}
        with self._okuma() as s:
            return {i: ad for i, ad in s.execute(select(KullaniciSatiri.id, KullaniciSatiri.ad).where(KullaniciSatiri.id.in_(idler)))}

    def update(self, user: User) -> User:
        with self._oturum() as s:
            satir = s.get(KullaniciSatiri, user.id)
            if satir is None:
                raise KeyError(user.id)
            _kullanici_satirina_yaz(user, satir)
            s.commit()
            return user

    def delete(self, user_id: int) -> None:
        # Topluluğun etkinliklerini veritabanı siler (etkinlikler.topluluk_id: ON DELETE CASCADE).
        with self._oturum() as s:
            s.execute(delete(KullaniciSatiri).where(KullaniciSatiri.id == user_id))
            s.commit()


class SqlEventRepository:
    def __init__(self, oturum_fabrikasi: sessionmaker[Session], okuma_fabrikasi: sessionmaker[Session] | None = None) -> None:
        self._oturum = oturum_fabrikasi
        self._okuma = okuma_fabrikasi or oturum_fabrikasi  # yalnızca okuyan metotlar kullanır

    def get(self, event_id: int) -> Event | None:
        with self._okuma() as s:
            satir = s.get(EtkinlikSatiri, event_id)
            return _etkinlige_cevir(satir) if satir else None

    def list(self, filtre: EtkinlikFiltresi) -> list[Event]:
        # Basit filtreler veritabanında uygulanır. Ardından arkadaşlarımızın _uyar fonksiyonu
        # tüm filtreyi bir kez daha uygular; böylece Türkçe harfli arama (İ/ı) ve tarih
        # filtresi bellekteki depoyla birebir aynı sonucu verir.
        sorgu = select(EtkinlikSatiri).order_by(EtkinlikSatiri.baslangic, EtkinlikSatiri.id)
        if filtre.kategori:
            sorgu = sorgu.where(EtkinlikSatiri.kategori == Kategori(filtre.kategori).value)
        if filtre.topluluk_id is not None:
            sorgu = sorgu.where(EtkinlikSatiri.topluluk_id == filtre.topluluk_id)
        if filtre.onay_durumu:
            sorgu = sorgu.where(EtkinlikSatiri.onay_durumu == OnayDurumu(filtre.onay_durumu).value)
        with self._okuma() as s:
            etkinlikler = [_etkinlige_cevir(satir) for satir in s.scalars(sorgu)]
        return [e for e in etkinlikler if _uyar(e, filtre)]

    def add(self, event: Event) -> Event:
        with self._oturum() as s:
            satir = EtkinlikSatiri()
            _etkinlik_satirina_yaz(event, satir)
            s.add(satir)
            s.commit()
            return _etkinlige_cevir(satir)

    def update(self, event: Event) -> Event:
        with self._oturum() as s:
            satir = s.get(EtkinlikSatiri, event.id)
            if satir is None:
                raise KeyError(event.id)
            _etkinlik_satirina_yaz(event, satir)
            s.commit()
            return event

    def delete(self, event_id: int) -> None:
        with self._oturum() as s:
            s.execute(delete(EtkinlikSatiri).where(EtkinlikSatiri.id == event_id))
            s.commit()


class SqlBelgeRepository:
    def __init__(self, oturum_fabrikasi: sessionmaker[Session], okuma_fabrikasi: sessionmaker[Session] | None = None) -> None:
        self._oturum = oturum_fabrikasi
        self._okuma = okuma_fabrikasi or oturum_fabrikasi  # yalnızca okuyan metotlar kullanır

    def ekle(self, topluluk_id: int, belge: Belge) -> None:
        with self._oturum() as s:
            s.add(BelgeSatiri(
                topluluk_id=topluluk_id, dosya_adi=belge.dosya_adi, icerik_turu=belge.icerik_turu, icerik=belge.icerik
            ))
            s.commit()

    def getir(self, topluluk_id: int) -> Belge | None:
        with self._okuma() as s:
            satir = s.get(BelgeSatiri, topluluk_id)
            return Belge(satir.dosya_adi, satir.icerik_turu, satir.icerik) if satir else None

    def adlar(self) -> dict[int, str]:
        with self._okuma() as s:
            return {i: ad for i, ad in s.execute(select(BelgeSatiri.topluluk_id, BelgeSatiri.dosya_adi))}

    def sil(self, topluluk_id: int) -> None:
        with self._oturum() as s:
            s.execute(delete(BelgeSatiri).where(BelgeSatiri.topluluk_id == topluluk_id))
            s.commit()


class SqlTakvimRepository:
    def __init__(self, oturum_fabrikasi: sessionmaker[Session], okuma_fabrikasi: sessionmaker[Session] | None = None) -> None:
        self._oturum = oturum_fabrikasi
        self._okuma = okuma_fabrikasi or oturum_fabrikasi  # yalnızca okuyan metotlar kullanır

    def ekle(self, kullanici_id: int, etkinlik_id: int) -> bool:
        # Aynı anda iki istek gelse de tek kayıt oluşur (unique kısıt: takvim_kayitlari_tekil).
        sorgu = (
            insert(TakvimSatiri)
            .values(kullanici_id=kullanici_id, etkinlik_id=etkinlik_id)
            .on_conflict_do_nothing(constraint="takvim_kayitlari_tekil")
            .returning(TakvimSatiri.id)
        )
        with self._oturum() as s:
            try:
                eklendi = s.scalar(sorgu) is not None
                s.commit()
            except IntegrityError:  # etkinlik bu sırada silinmiş
                s.rollback()
                raise KeyError(etkinlik_id)
            return eklendi

    def sil(self, kullanici_id: int, etkinlik_id: int) -> None:
        with self._oturum() as s:
            s.execute(delete(TakvimSatiri).where(
                TakvimSatiri.kullanici_id == kullanici_id, TakvimSatiri.etkinlik_id == etkinlik_id
            ))
            s.commit()

    def etkinlik_idleri(self, kullanici_id: int) -> set[int]:
        with self._okuma() as s:
            return set(s.scalars(select(TakvimSatiri.etkinlik_id).where(TakvimSatiri.kullanici_id == kullanici_id)))


# --- DATABASE_URL doluysa kullanılacak tek örnekler ----------------------------------

@lru_cache
def get_sql_user_repository() -> SqlUserRepository | None:
    fabrika = get_session_factory()
    return SqlUserRepository(fabrika, get_read_session_factory()) if fabrika else None


@lru_cache
def get_sql_event_repository() -> SqlEventRepository | None:
    fabrika = get_session_factory()
    return SqlEventRepository(fabrika, get_read_session_factory()) if fabrika else None


@lru_cache
def get_sql_belge_repository() -> SqlBelgeRepository | None:
    fabrika = get_session_factory()
    return SqlBelgeRepository(fabrika, get_read_session_factory()) if fabrika else None


@lru_cache
def get_sql_takvim_repository() -> SqlTakvimRepository | None:
    fabrika = get_session_factory()
    return SqlTakvimRepository(fabrika, get_read_session_factory()) if fabrika else None
