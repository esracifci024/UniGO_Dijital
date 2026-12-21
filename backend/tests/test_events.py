from datetime import datetime, timedelta

import pytest

from app.core.security import create_access_token, hash_password
from app.core.zaman import TR
from app.models.event import Event, Kategori
from app.models.user import OnayDurumu, Rol, User
from tests.conftest import SIMDI

API = "/api/v1"

YENI = {
    "baslik": "Yapay Zeka Zirvesi",
    "kategori": "Konferans",
    "baslangic": "2026-12-10T14:00",
    "konum_adi": "Tınaztepe Kampüsü, Kültür Merkezi",
    "enlem": 38.371,
    "boylam": 27.203,
}


def hesap(repo, rol, ad, onay=OnayDurumu.ONAYLANDI):
    return repo.add(User(eposta=f"{ad.split()[0].lower()}@deu.edu.tr", sifre_hash=hash_password("x1234567"), rol=rol, ad=ad, onay_durumu=onay))


def auth(user):
    return {"Authorization": f"Bearer {create_access_token(user.id, user.rol.value)}"}


def etkinlik(event_repo, topluluk, baslik="Etkinlik", gun=3, onay=OnayDurumu.ONAYLANDI, **kw):
    return event_repo.add(Event(
        baslik=baslik,
        kategori=kw.pop("kategori", Kategori.ETKINLIK),
        baslangic=kw.pop("baslangic", SIMDI + timedelta(days=gun)),
        konum_adi=kw.pop("konum_adi", "Tınaztepe Kampüsü"),
        topluluk_id=topluluk.id,
        onay_durumu=onay,
        **kw,
    ))


@pytest.fixture
def muzik(repo):
    return hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")


@pytest.fixture
def tiyatro(repo):
    return hesap(repo, Rol.TOPLULUK, "Tiyatro Topluluğu")


@pytest.fixture
def ogrenci(repo):
    return hesap(repo, Rol.OGRENCI, "Ayşe Yılmaz")


@pytest.fixture
def sks(repo):
    return hesap(repo, Rol.SKS, "SKS Birimi")


# --- Listeleme ve görünürlük ---

def test_ziyaretci_yalnizca_onaylanmis_etkinlikleri_tarih_sirasiyla_gorur(client, event_repo, muzik):
    etkinlik(event_repo, muzik, "Sonra", gun=5)
    etkinlik(event_repo, muzik, "Önce", gun=1)
    etkinlik(event_repo, muzik, "Bekleyen", onay=OnayDurumu.BEKLIYOR)
    etkinlik(event_repo, muzik, "Reddedilen", onay=OnayDurumu.REDDEDILDI)
    r = client.get(f"{API}/events")
    assert r.status_code == 200
    assert [e["baslik"] for e in r.json()] == ["Önce", "Sonra"]


def test_yanit_on_yuz_alanlarini_icerir(client, event_repo, muzik):
    etkinlik(event_repo, muzik, "Konser", baslangic=datetime(2026, 12, 10, 14, 0, tzinfo=TR), enlem=38.37, boylam=27.2)
    e = client.get(f"{API}/events").json()[0]
    assert e["topluluk"] == "Müzik Topluluğu"
    assert e["topluluk_id"] == muzik.id
    assert e["baslangic"] == "2026-12-10T14:00:00+03:00"
    assert e["bitis"] == "2026-12-10T16:00:00+03:00"  # bitiş verilmezse 2 saat
    assert e["durum"] == "yaklaşan"
    assert e["onay_durumu"] == "onaylandi"
    assert {"konum_adi", "enlem", "boylam", "kategori"} <= e.keys()


def test_zaman_durumu_hesaplanir(client, event_repo, muzik):
    etkinlik(event_repo, muzik, "Gelecek", gun=1)
    etkinlik(event_repo, muzik, "Şimdi", baslangic=SIMDI - timedelta(hours=1))
    etkinlik(event_repo, muzik, "Geçmiş", gun=-2)
    durumlar = {e["baslik"]: e["durum"] for e in client.get(f"{API}/events").json()}
    assert durumlar == {"Geçmiş": "tamamlandı", "Şimdi": "devam ediyor", "Gelecek": "yaklaşan"}


@pytest.mark.parametrize(
    ("parametre", "beklenen"),
    [
        ({"kategori": "Konser"}, ["Kış Konseri"]),
        ({"durum": "tamamlandı"}, ["Eski Atölye"]),
        ({"tarih": "2026-12-09"}, ["Kış Konseri"]),
        ({"konum": "dokuzçeşmeler"}, ["Eski Atölye", "Seminer"]),
        ({"q": "KONSER"}, ["Kış Konseri"]),
        ({"q": "izmir"}, ["Seminer"]),
    ],
)
def test_filtreler(client, event_repo, muzik, parametre, beklenen):
    etkinlik(event_repo, muzik, "Kış Konseri", gun=4, kategori=Kategori.KONSER)
    etkinlik(event_repo, muzik, "Eski Atölye", gun=-3, kategori=Kategori.ATOLYE, konum_adi="Dokuzçeşmeler Kampüsü")
    etkinlik(event_repo, muzik, "Seminer", gun=1, kategori=Kategori.SEMINER, konum_adi="Dokuzçeşmeler Kampüsü", aciklama="İzmir girişimcileri")
    r = client.get(f"{API}/events", params=parametre)
    assert r.status_code == 200
    assert [e["baslik"] for e in r.json()] == beklenen


def test_topluluga_gore_filtre(client, event_repo, muzik, tiyatro):
    etkinlik(event_repo, muzik, "Konser")
    etkinlik(event_repo, tiyatro, "Oyun")
    r = client.get(f"{API}/events", params={"topluluk_id": tiyatro.id})
    assert [e["baslik"] for e in r.json()] == ["Oyun"]


def test_gecersiz_filtre_turkce_hata(client):
    r = client.get(f"{API}/events", params={"kategori": "Parti"})
    assert r.status_code == 422
    assert r.json()["detail"].startswith("Kategori şunlardan biri olmalı")
    r = client.get(f"{API}/events", params={"tarih": "dün"})
    assert r.json()["detail"].startswith("Tarih geçerli bir tarih olmalı")


def test_onaysiz_etkinlik_listesini_yalnizca_sks_gorur(client, event_repo, muzik, ogrenci, sks):
    etkinlik(event_repo, muzik, "Bekleyen", onay=OnayDurumu.BEKLIYOR)
    assert client.get(f"{API}/events", params={"onay_durumu": "bekliyor"}).status_code == 403
    assert client.get(f"{API}/events", params={"onay_durumu": "bekliyor"}, headers=auth(ogrenci)).status_code == 403
    r = client.get(f"{API}/events", params={"onay_durumu": "bekliyor"}, headers=auth(sks))
    assert [e["baslik"] for e in r.json()] == ["Bekleyen"]
    assert len(client.get(f"{API}/events", headers=auth(sks)).json()) == 1  # SKS filtresiz tümünü görür


def test_gecersiz_belirtecle_liste_401(client):
    assert client.get(f"{API}/events", headers={"Authorization": "Bearer bozuk"}).status_code == 401


def test_detay_gorunurlugu(client, event_repo, muzik, tiyatro, sks):
    bekleyen = etkinlik(event_repo, muzik, "Bekleyen", onay=OnayDurumu.BEKLIYOR)
    yol = f"{API}/events/{bekleyen.id}"
    assert client.get(yol).status_code == 404
    assert client.get(yol, headers=auth(tiyatro)).status_code == 404
    assert client.get(yol, headers=auth(muzik)).status_code == 200
    assert client.get(yol, headers=auth(sks)).status_code == 200
    assert client.get(f"{API}/events/999").json()["detail"] == "Etkinlik bulunamadı."


def test_toplulugun_kendi_etkinlikleri(client, event_repo, muzik, tiyatro, ogrenci):
    etkinlik(event_repo, muzik, "Onaylı")
    etkinlik(event_repo, muzik, "Bekleyen", onay=OnayDurumu.BEKLIYOR)
    etkinlik(event_repo, tiyatro, "Başkasının")
    r = client.get(f"{API}/events/mine", headers=auth(muzik))
    assert sorted(e["baslik"] for e in r.json()) == ["Bekleyen", "Onaylı"]
    assert client.get(f"{API}/events/mine", headers=auth(ogrenci)).status_code == 403


# --- Oluşturma ---

def test_topluluk_etkinlik_olusturur_hemen_yayinda(client, event_repo, muzik):
    r = client.post(f"{API}/events", json=YENI, headers=auth(muzik))
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["onay_durumu"] == "onaylandi"
    assert body["topluluk"] == "Müzik Topluluğu"
    assert body["baslangic"] == "2026-12-10T14:00:00+03:00"
    # Katılım alanlarının varsayılanları
    assert (body["katilim_formu_url"], body["katilim_onayi_gerekli"], body["basvuru_acik"]) == (None, False, True)
    assert [e["id"] for e in client.get(f"{API}/events").json()] == [body["id"]]


def test_katilim_alanlari_ile_olusturma(client, muzik):
    govde = {**YENI, "katilim_formu_url": "https://forms.example.com/zirve", "katilim_onayi_gerekli": True}
    body = client.post(f"{API}/events", json=govde, headers=auth(muzik)).json()
    assert body["katilim_formu_url"] == "https://forms.example.com/zirve"
    assert body["katilim_onayi_gerekli"] is True


@pytest.mark.parametrize(
    ("alanlar", "mesaj"),
    [
        ({"katilim_formu_url": "www.ornek.com"}, "Bağlantı http:// ya da https:// ile başlamalı."),
        ({"katilim_formu_url": "https://"}, "Bağlantı http:// ya da https:// ile başlamalı."),
        ({"katilim_formu_url": "https://ornek.com/" + "a" * 500}, "Katılım formu bağlantısı en fazla 500 karakter olabilir."),
        ({"basvuru_acik": "belki"}, "Başvuru durumu true ya da false olmalı."),
    ],
)
def test_katilim_alani_dogrulama(client, muzik, alanlar, mesaj):
    r = client.post(f"{API}/events", json={**YENI, **alanlar}, headers=auth(muzik))
    assert r.status_code == 422
    assert r.json()["detail"] == mesaj


def test_basvurular_kapaninca_form_baglantisi_yalnizca_yoneticilere_gorunur(client, event_repo, muzik, ogrenci, sks):
    e = etkinlik(event_repo, muzik, katilim_formu_url="https://forms.example.com/konser")
    r = client.patch(f"{API}/events/{e.id}", json={"basvuru_acik": False}, headers=auth(muzik))
    assert r.json()["basvuru_acik"] is False
    assert r.json()["katilim_formu_url"] == "https://forms.example.com/konser"  # sahibi görmeye devam eder

    assert client.get(f"{API}/events/{e.id}").json()["katilim_formu_url"] is None
    assert client.get(f"{API}/events", headers=auth(ogrenci)).json()[0]["katilim_formu_url"] is None
    assert client.get(f"{API}/events/{e.id}", headers=auth(sks)).json()["katilim_formu_url"] == "https://forms.example.com/konser"
    assert client.get(f"{API}/events/mine", headers=auth(muzik)).json()[0]["katilim_formu_url"] == "https://forms.example.com/konser"

    r = client.patch(f"{API}/events/{e.id}", json={"basvuru_acik": True}, headers=auth(muzik))
    assert client.get(f"{API}/events/{e.id}").json()["katilim_formu_url"] == "https://forms.example.com/konser"


@pytest.mark.parametrize("kim", [None, "ogrenci", "sks"])
def test_topluluk_disinda_kimse_etkinlik_olusturamaz(client, kim, ogrenci, sks):
    basliklar = {"ogrenci": auth(ogrenci), "sks": auth(sks)}.get(kim, {})
    r = client.post(f"{API}/events", json=YENI, headers=basliklar)
    assert r.status_code == (401 if kim is None else 403)


def test_onaysiz_topluluk_etkinlik_olusturamaz(client, repo):
    bekleyen = hesap(repo, Rol.TOPLULUK, "Yeni Topluluk", OnayDurumu.BEKLIYOR)
    r = client.post(f"{API}/events", json=YENI, headers=auth(bekleyen))
    assert r.status_code == 403


@pytest.mark.parametrize(
    ("degisiklik", "mesaj"),
    [
        ({"baslangic": "2026-12-01T10:00"}, "Etkinlik başlangıcı geçmiş bir zaman olamaz."),
        ({"bitis": "2026-12-10T13:00"}, "Bitiş saati başlangıç saatinden sonra olmalı."),
        ({"boylam": None}, "Enlem ve boylam birlikte girilmeli."),
        ({"baslik": "  a "}, "Başlık en az 3 karakter olmalı."),
        ({"kategori": "Parti"}, "Kategori şunlardan biri olmalı: Konferans, Seminer, Konser, Atölye, Etkinlik."),
        ({"baslangic": "yarın"}, "Başlangıç geçerli bir tarih ve saat olmalı (ör. 2026-12-10T14:00)."),
        ({"enlem": 120}, "Enlem en fazla 90 olmalı."),
    ],
)
def test_olusturma_dogrulama_mesajlari(client, muzik, degisiklik, mesaj):
    r = client.post(f"{API}/events", json={**YENI, **degisiklik}, headers=auth(muzik))
    assert r.status_code == 422
    assert r.json()["detail"] == mesaj


def test_eksik_alan(client, muzik):
    govde = {k: v for k, v in YENI.items() if k != "konum_adi"}
    r = client.post(f"{API}/events", json=govde, headers=auth(muzik))
    assert r.json()["detail"] == "Konum alanı zorunludur."


# --- Güncelleme ---

def test_duzenleme_onay_durumunu_degistirmez(client, event_repo, muzik):
    e = etkinlik(event_repo, muzik, "Eski başlık")
    r = client.patch(f"{API}/events/{e.id}", json={"baslik": "Yeni başlık"}, headers=auth(muzik))
    assert r.status_code == 200, r.text
    assert r.json()["baslik"] == "Yeni başlık"
    assert r.json()["onay_durumu"] == "onaylandi"
    assert r.json()["konum_adi"] == "Tınaztepe Kampüsü"  # gönderilmeyen alan değişmez

    kaldirilan = etkinlik(event_repo, muzik, "Kaldırılan", onay=OnayDurumu.REDDEDILDI, red_aciklamasi="Uygunsuz içerik.")
    r = client.patch(f"{API}/events/{kaldirilan.id}", json={"baslik": "Düzeltilmiş"}, headers=auth(muzik))
    assert (r.json()["onay_durumu"], r.json()["red_aciklamasi"]) == ("reddedildi", "Uygunsuz içerik.")


def test_sks_her_etkinligi_duzenleyebilir(client, event_repo, muzik, sks):
    e = etkinlik(event_repo, muzik, "Konser")
    r = client.patch(f"{API}/events/{e.id}", json={"konum_adi": "Dokuzçeşmeler Kampüsü"}, headers=auth(sks))
    assert r.status_code == 200, r.text
    assert r.json()["konum_adi"] == "Dokuzçeşmeler Kampüsü" and r.json()["onay_durumu"] == "onaylandi"

    # Kayıt düzeltmek için tamamlanmış etkinliği de düzenleyebilir
    eski = etkinlik(event_repo, muzik, "Eski konser", gun=-2)
    r = client.patch(f"{API}/events/{eski.id}", json={"baslik": "Eski konser (ertelendi)"}, headers=auth(sks))
    assert r.status_code == 200


def test_ogrenci_etkinlik_duzenleyemez(client, event_repo, muzik, ogrenci):
    e = etkinlik(event_repo, muzik)
    assert client.patch(f"{API}/events/{e.id}", json={"baslik": "Ele geçirildi"}, headers=auth(ogrenci)).status_code == 403
    assert client.patch(f"{API}/events/{e.id}", json={"baslik": "Ele geçirildi"}).status_code == 401


def test_gecersiz_guncelleme_kaydi_bozmaz(client, event_repo, muzik):
    e = etkinlik(event_repo, muzik, "Konser")
    r = client.patch(f"{API}/events/{e.id}", json={"bitis": (e.baslangic - timedelta(hours=1)).isoformat()}, headers=auth(muzik))
    assert r.status_code == 422
    kayit = event_repo.get(e.id)
    assert kayit.bitis is None and kayit.onay_durumu == OnayDurumu.ONAYLANDI


def test_baskasinin_etkinligi_duzenlenemez(client, event_repo, muzik, tiyatro):
    e = etkinlik(event_repo, muzik)
    r = client.patch(f"{API}/events/{e.id}", json={"baslik": "Ele geçirildi"}, headers=auth(tiyatro))
    assert r.status_code == 403


def test_tamamlanmis_etkinlik_duzenlenemez(client, event_repo, muzik):
    e = etkinlik(event_repo, muzik, gun=-2)
    r = client.patch(f"{API}/events/{e.id}", json={"baslik": "Geç kaldık"}, headers=auth(muzik))
    assert r.status_code == 409


@pytest.mark.parametrize("alan", ["baslik", "basvuru_acik", "katilim_onayi_gerekli"])
def test_zorunlu_alan_null_yapilamaz(client, event_repo, muzik, alan):
    e = etkinlik(event_repo, muzik)
    r = client.patch(f"{API}/events/{e.id}", json={alan: None}, headers=auth(muzik))
    assert r.status_code == 422


def test_form_baglantisi_bos_gonderilince_kaldirilir(client, event_repo, muzik):
    e = etkinlik(event_repo, muzik, katilim_formu_url="https://forms.example.com/a")
    r = client.patch(f"{API}/events/{e.id}", json={"katilim_formu_url": "  "}, headers=auth(muzik))
    assert r.json()["katilim_formu_url"] is None


# --- Silme ---

def test_sahibi_ve_sks_silebilir_baskasi_silemez(client, event_repo, muzik, tiyatro, ogrenci, sks):
    a = etkinlik(event_repo, muzik, "A")
    b = etkinlik(event_repo, muzik, "B")
    assert client.delete(f"{API}/events/{a.id}", headers=auth(tiyatro)).status_code == 403
    assert client.delete(f"{API}/events/{a.id}", headers=auth(ogrenci)).status_code == 403
    assert client.delete(f"{API}/events/{a.id}", headers=auth(muzik)).status_code == 204
    assert client.delete(f"{API}/events/{b.id}", headers=auth(sks)).status_code == 204
    assert event_repo.get(a.id) is None and event_repo.get(b.id) is None
    assert client.delete(f"{API}/events/{a.id}", headers=auth(muzik)).status_code == 404


@pytest.mark.parametrize("yol", ["/events", "/communities", "/sks/reports/events.csv"])
def test_listeler_her_topluluk_icin_ayri_sorgu_yapmaz(client, repo, event_repo, sks, monkeypatch, yol):
    """Supabase'e her gidiş ~0,5 sn sürer; sorgu sayısı topluluk sayısıyla artmamalı (UNI-66)."""
    for i in range(8):
        etkinlik(event_repo, repo.add(User(eposta=f"t{i}@deu.edu.tr", sifre_hash="x", rol=Rol.TOPLULUK, ad=f"Topluluk {i}")), f"E{i}")
    sayac = []
    for depo, adlar in ((repo, ("get_by_id", "list", "adlar")), (event_repo, ("get", "list"))):
        for ad in adlar:
            asil = getattr(depo, ad)
            monkeypatch.setattr(depo, ad, lambda *a, _asil=asil, _ad=ad, **k: sayac.append(_ad) or _asil(*a, **k))
    assert client.get(API + yol, headers=auth(sks)).status_code == 200
    assert len(sayac) <= 3, sayac  # oturumdaki kullanıcı + etkinlikler + topluluklar
