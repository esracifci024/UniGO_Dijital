"""Supabase (PostgreSQL) depolarının testleri (UNI-37).

Bu testler .env içindeki DATABASE_URL ile gerçek veritabanına bağlanır. Veritabanı bütün
ekip tarafından ortak kullanıldığı için her test bir işlem (transaction) içinde çalışır ve
test bitince bu işlem geri alınır (rollback). Böylece testlerin eklediği kullanıcı ve
etkinlikler kalıcı olmaz, gerçek verilere dokunulmaz. Tek iz, id numaralarında atlamalardır.

DATABASE_URL boşsa bu dosyadaki testler hata vermez, "atlandı" (skipped) olarak geçer.
"""

from datetime import datetime, timedelta
from uuid import uuid4

import pytest
from sqlalchemy import inspect
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.zaman import TR
from app.models.belge import Belge
from app.models.event import Event, Kategori
from app.models.user import OnayDurumu, Rol, Sinif, User
from app.repositories.events import EtkinlikFiltresi
from app.repositories.sql_depolar import SqlBelgeRepository, SqlEventRepository, SqlTakvimRepository, SqlUserRepository

if not get_settings().database_url:
    pytest.skip("DATABASE_URL boş; Supabase depo testleri atlandı.", allow_module_level=True)

from app.db.baglanti import get_engine  # noqa: E402  (yalnızca bağlantı adresi varsa gerekli)


# --- Ortak hazırlık ---------------------------------------------------------------------

@pytest.fixture
def oturum_fabrikasi():
    """Test boyunca açık kalan tek bir işlem. Depoların commit'leri yalnızca ara kayıt
    noktası (savepoint) olur; test bitince dıştaki işlem geri alınır ve hiçbir şey kalmaz."""
    baglanti = get_engine().connect()
    dis_islem = baglanti.begin()
    fabrika = sessionmaker(bind=baglanti, expire_on_commit=False, join_transaction_mode="create_savepoint")
    yield fabrika
    dis_islem.rollback()
    baglanti.close()


@pytest.fixture
def user_repo(oturum_fabrikasi):
    return SqlUserRepository(oturum_fabrikasi)


@pytest.fixture
def event_repo(oturum_fabrikasi):
    return SqlEventRepository(oturum_fabrikasi)


def _eposta() -> str:
    # Gerçek hesaplarla çakışmasın diye her seferinde farklı bir test adresi.
    return f"test-{uuid4().hex[:10]}@ornek.com"


def _kullanici(rol: Rol = Rol.OGRENCI, onay: OnayDurumu = OnayDurumu.ONAYLANDI, **alanlar) -> User:
    return User(
        eposta=alanlar.pop("eposta", _eposta()),
        sifre_hash="test-hash",
        rol=rol,
        ad=alanlar.pop("ad", "Test Kullanıcı"),
        onay_durumu=onay,
        **alanlar,
    )


@pytest.fixture
def topluluk(user_repo):
    return user_repo.add(_kullanici(rol=Rol.TOPLULUK, ad="Test Topluluğu"))


def _etkinlik(topluluk_id: int, **alanlar) -> Event:
    return Event(
        baslik=alanlar.pop("baslik", "Test Etkinliği"),
        kategori=alanlar.pop("kategori", Kategori.SEMINER),
        baslangic=alanlar.pop("baslangic", datetime(2027, 3, 10, 19, 0, tzinfo=TR)),
        konum_adi=alanlar.pop("konum_adi", "Tınaztepe Kampüsü"),
        topluluk_id=topluluk_id,
        **alanlar,
    )


# --- 1-4: Kullanıcı deposu ---------------------------------------------------------------

def test_kullanici_eklenir_ve_id_ile_eposta_ile_bulunur(user_repo):
    eklenen = user_repo.add(_kullanici(eposta="Test-" + uuid4().hex[:8] + "@ORNEK.com",
                                       bolum="Bilgisayar Mühendisliği", sinif=Sinif.YUKSEK_LISANS,
                                       ilgi_alanlari=["müzik", "yazılım"]))

    assert eklenen.id is not None
    assert eklenen.eposta == eklenen.eposta.lower()  # e-posta küçük harfle saklanır

    bulunan = user_repo.get_by_id(eklenen.id)
    assert bulunan == eklenen
    assert bulunan.rol is Rol.OGRENCI
    assert bulunan.ilgi_alanlari == ["müzik", "yazılım"]

    # Büyük harfle aransa da bulunur.
    assert user_repo.get_by_email(eklenen.eposta.upper()).id == eklenen.id


def test_olmayan_kullanici_none_doner(user_repo):
    assert user_repo.get_by_id(999_999_999_999) is None
    assert user_repo.get_by_email(_eposta()) is None


def test_ayni_eposta_ile_ikinci_kayit_engellenir(user_repo):
    eposta = _eposta()
    user_repo.add(_kullanici(eposta=eposta))

    with pytest.raises(ValueError, match="kayıtlı bir hesap var"):
        user_repo.add(_kullanici(eposta=eposta.upper()))


def test_kullanici_listesi_rol_ve_onay_durumuna_gore_suzulur(user_repo):
    ogrenci = user_repo.add(_kullanici(rol=Rol.OGRENCI))
    bekleyen = user_repo.add(_kullanici(rol=Rol.TOPLULUK, onay=OnayDurumu.BEKLIYOR))
    onayli = user_repo.add(_kullanici(rol=Rol.TOPLULUK, onay=OnayDurumu.ONAYLANDI))

    # Veritabanında gerçek kullanıcılar da var; bu yüzden yalnızca test kullanıcılarına bakıyoruz.
    bekleyen_topluluk_idleri = {u.id for u in user_repo.list(rol=Rol.TOPLULUK, onay_durumu=OnayDurumu.BEKLIYOR)}
    assert bekleyen.id in bekleyen_topluluk_idleri
    assert onayli.id not in bekleyen_topluluk_idleri
    assert ogrenci.id not in bekleyen_topluluk_idleri

    topluluklar = user_repo.list(rol=Rol.TOPLULUK)
    assert {bekleyen.id, onayli.id} <= {u.id for u in topluluklar}
    assert all(u.rol is Rol.TOPLULUK for u in topluluklar)
    assert [u.id for u in topluluklar] == sorted(u.id for u in topluluklar)  # id sırasıyla


def test_kullanici_guncellenir(user_repo):
    kullanici = user_repo.add(_kullanici(rol=Rol.TOPLULUK, onay=OnayDurumu.BEKLIYOR))

    kullanici.onay_durumu = OnayDurumu.REDDEDILDI
    kullanici.red_aciklamasi = "Eksik belge"
    user_repo.update(kullanici)

    guncel = user_repo.get_by_id(kullanici.id)
    assert guncel.onay_durumu is OnayDurumu.REDDEDILDI
    assert guncel.red_aciklamasi == "Eksik belge"


def test_olmayan_kullaniciyi_guncellemek_hata_verir(user_repo):
    with pytest.raises(KeyError):
        user_repo.update(_kullanici(id=999_999_999_999))


# --- 5-7: Etkinlik deposu ----------------------------------------------------------------

def test_etkinlik_eklenir_bulunur_guncellenir_silinir(event_repo, topluluk):
    eklenen = event_repo.add(_etkinlik(topluluk.id, aciklama="İlk açıklama", enlem=38.37, boylam=27.20))
    assert eklenen.id is not None

    bulunan = event_repo.get(eklenen.id)
    assert bulunan == eklenen
    assert bulunan.kategori is Kategori.SEMINER
    assert bulunan.onay_durumu is OnayDurumu.ONAYLANDI  # UNI-27: etkinlikler eklendiği anda yayında

    bulunan.baslik = "Yeni Başlık"
    bulunan.onay_durumu = OnayDurumu.REDDEDILDI
    bulunan.gorsel_url = "https://ornek.supabase.co/foto.png"  # UNI-70
    event_repo.update(bulunan)
    guncel = event_repo.get(eklenen.id)
    assert guncel.baslik == "Yeni Başlık"
    assert guncel.onay_durumu is OnayDurumu.REDDEDILDI
    assert guncel.gorsel_url == "https://ornek.supabase.co/foto.png"

    event_repo.delete(eklenen.id)
    assert event_repo.get(eklenen.id) is None


def test_katilim_ve_basvuru_alanlari_saklanir(user_repo, event_repo, topluluk):
    """UNI-27 sütunları: katilim_formu_url, katilim_onayi_gerekli, basvuru_acik ve basvuru_url."""
    e = event_repo.add(_etkinlik(topluluk.id))
    assert (e.katilim_formu_url, e.katilim_onayi_gerekli, e.basvuru_acik) == (None, False, True)

    e.katilim_formu_url = "https://forms.example.com/test"
    e.katilim_onayi_gerekli = True
    e.basvuru_acik = False
    event_repo.update(e)
    guncel = event_repo.get(e.id)
    assert (guncel.katilim_formu_url, guncel.katilim_onayi_gerekli, guncel.basvuru_acik) == ("https://forms.example.com/test", True, False)

    topluluk.basvuru_url = "https://forms.example.com/uyelik"
    topluluk.logo_url = "https://ornek.example.com/logo.png"
    user_repo.update(topluluk)
    assert user_repo.get_by_id(topluluk.id).basvuru_url == "https://forms.example.com/uyelik"
    assert user_repo.get_by_id(topluluk.id).logo_url == "https://ornek.example.com/logo.png"


def test_olmayan_etkinlik(event_repo, topluluk):
    assert event_repo.get(999_999_999_999) is None
    with pytest.raises(KeyError):
        event_repo.update(_etkinlik(topluluk.id, id=999_999_999_999))
    event_repo.delete(999_999_999_999)  # olmayan etkinliği silmek hata vermez


def test_etkinlik_listesi_suzulur_ve_baslangica_gore_siralanir(event_repo, topluluk):
    gec = event_repo.add(_etkinlik(topluluk.id, baslik="Bahar Konseri", kategori=Kategori.KONSER,
                                   baslangic=datetime(2027, 4, 1, 20, 0, tzinfo=TR),
                                   konum_adi="İzmir Sanat"))
    erken = event_repo.add(_etkinlik(topluluk.id, baslik="Yapay Zekâ Semineri",
                                     baslangic=datetime(2027, 3, 1, 14, 0, tzinfo=TR)))

    # Yalnızca test topluluğunun etkinlikleri, başlangıç saatine göre sıralı.
    assert [e.id for e in event_repo.list(EtkinlikFiltresi(topluluk_id=topluluk.id))] == [erken.id, gec.id]

    konserler = event_repo.list(EtkinlikFiltresi(topluluk_id=topluluk.id, kategori=Kategori.KONSER))
    assert [e.id for e in konserler] == [gec.id]

    # Türkçe harfler: "izmir" araması "İzmir"i, "IŞIK" ise bulunmayan bir şeyi arar.
    assert [e.id for e in event_repo.list(EtkinlikFiltresi(topluluk_id=topluluk.id, arama="izmir"))] == [gec.id]
    assert [e.id for e in event_repo.list(EtkinlikFiltresi(topluluk_id=topluluk.id, konum="İZMİR"))] == [gec.id]
    assert event_repo.list(EtkinlikFiltresi(topluluk_id=topluluk.id, arama="IŞIK")) == []

    # Tarih filtresi: 15 Mart'tan itibaren yalnızca konser kalır.
    sonra = event_repo.list(EtkinlikFiltresi(topluluk_id=topluluk.id, tarihten_itibaren=datetime(2027, 3, 15).date()))
    assert [e.id for e in sonra] == [gec.id]


def test_saatler_turkiye_saatiyle_geri_gelir(event_repo, topluluk):
    baslangic = datetime(2027, 3, 10, 19, 0, tzinfo=TR)
    eklenen = event_repo.add(_etkinlik(topluluk.id, baslangic=baslangic,
                                       bitis=baslangic + timedelta(hours=2)))

    bulunan = event_repo.get(eklenen.id)
    assert bulunan.baslangic == baslangic
    assert bulunan.baslangic.hour == 19  # 16:00 UTC değil, 19:00 Türkiye saati
    assert bulunan.baslangic.utcoffset() == timedelta(hours=3)
    assert bulunan.bitis.utcoffset() == timedelta(hours=3)
    assert bulunan.olusturma.utcoffset() == timedelta(hours=3)


# --- 8: Topluluk silinince etkinlikleri de silinir (UNI-57) --------------------------

def test_topluluk_silinince_etkinlikleri_de_silinir(user_repo, event_repo, topluluk):
    e1 = event_repo.add(_etkinlik(topluluk.id))
    e2 = event_repo.add(_etkinlik(topluluk.id, baslik="İkinci Etkinlik"))

    user_repo.delete(topluluk.id)

    assert user_repo.get_by_id(topluluk.id) is None
    assert event_repo.get(e1.id) is None
    assert event_repo.get(e2.id) is None


# --- Topluluk belgeleri (UNI-59) ----------------------------------------------------------

def test_belge_eklenir_okunur_toplulukla_silinir(oturum_fabrikasi, user_repo, topluluk):
    if not inspect(get_engine()).has_table("topluluk_belgeleri"):
        pytest.skip("topluluk_belgeleri tablosu veritabanında henüz yok.")
    belgeler = SqlBelgeRepository(oturum_fabrikasi)
    belge = Belge("tüzük.pdf", "application/pdf", b"%PDF-1.4 \x00\xff")
    belgeler.ekle(topluluk.id, belge)
    assert belgeler.getir(topluluk.id) == belge
    assert belgeler.adlar()[topluluk.id] == "tüzük.pdf"
    user_repo.delete(topluluk.id)  # CASCADE
    assert belgeler.getir(topluluk.id) is None


# --- 9: Takvim kayıtları (UNI-64) ---------------------------------------------------------

def test_takvim_kaydi_eklenir_tekrarlanmaz_silinir(oturum_fabrikasi, user_repo, event_repo, topluluk):
    takvim = SqlTakvimRepository(oturum_fabrikasi)
    ogrenci = user_repo.add(_kullanici())
    e1, e2 = event_repo.add(_etkinlik(topluluk.id)), event_repo.add(_etkinlik(topluluk.id))

    assert takvim.ekle(ogrenci.id, e1.id) is True
    assert takvim.ekle(ogrenci.id, e1.id) is False  # unique kısıt: ikinci kayıt oluşmaz
    assert takvim.ekle(ogrenci.id, e2.id) is True
    assert takvim.etkinlik_idleri(ogrenci.id) == {e1.id, e2.id}

    takvim.sil(ogrenci.id, e1.id)
    takvim.sil(ogrenci.id, e1.id)  # olmayan kaydı silmek hata vermez
    assert takvim.etkinlik_idleri(ogrenci.id) == {e2.id}

    event_repo.delete(e2.id)  # etkinlik silinince takvim kaydı da silinir (CASCADE)
    assert takvim.etkinlik_idleri(ogrenci.id) == set()
    with pytest.raises(KeyError):
        takvim.ekle(ogrenci.id, e2.id)


def test_adlar_tek_sorguda_okunur(user_repo, topluluk):
    diger = user_repo.add(_kullanici(rol=Rol.TOPLULUK, ad="Diğer Topluluk"))
    assert user_repo.adlar([topluluk.id, diger.id, diger.id, -1]) == {topluluk.id: "Test Topluluğu", diger.id: "Diğer Topluluk"}
    assert user_repo.adlar([]) == {}
