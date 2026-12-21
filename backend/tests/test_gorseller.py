"""Etkinlik fotoğrafı yükleme (UNI-70). Gerçek Storage'a dosya yüklenmez."""

from dataclasses import replace

import httpx
import pytest

from app.core.config import Settings
from app.main import app
from app.models.user import OnayDurumu
from app.repositories import gorseller
from app.repositories.gorseller import DepolamaHatasi, SupabaseGorselDeposu, get_gorsel_deposu
from tests.test_events import API, auth, etkinlik, muzik, ogrenci, sks, tiyatro  # noqa: F401  (fixture'lar)

JPG = b"\xff\xd8\xff\xe0 foto"
PNG = b"\x89PNG\r\n\x1a\n foto"
WEBP = b"RIFF\x10\x00\x00\x00WEBPVP8 "


def yukle(client, e, user=None, icerik=JPG, ad="afis.jpg"):
    return client.post(f"{API}/events/{e.id}/image", headers=auth(user) if user else None, files={"gorsel": (ad, icerik, "image/jpeg")})


@pytest.mark.parametrize("icerik,tur", [(JPG, "image/jpeg"), (PNG, "image/png"), (WEBP, "image/webp")])
def test_topluluk_fotograf_yukler(client, event_repo, gorsel_deposu, muzik, icerik, tur):
    e = etkinlik(event_repo, muzik, "Konser")
    assert client.get(f"{API}/events/{e.id}").json()["gorsel_url"] is None
    r = yukle(client, e, muzik, icerik)
    assert r.status_code == 200
    url = r.json()["gorsel_url"]
    assert gorsel_deposu.dosyalar == {url: (icerik, tur)}  # tür içerikten anlaşılır
    # Liste, detay ve topluluk sayfası aynı adresi döndürür.
    assert client.get(f"{API}/events").json()[0]["gorsel_url"] == url
    assert client.get(f"{API}/events/{e.id}").json()["gorsel_url"] == url
    assert client.get(f"{API}/communities/{muzik.id}").json()["etkinlikler"][0]["gorsel_url"] == url


def test_yeni_fotograf_eskisinin_yerine_gecer_duzenleme_korur(client, event_repo, gorsel_deposu, muzik, sks):
    e = etkinlik(event_repo, muzik, "Konser")
    yukle(client, e, muzik)
    url = yukle(client, e, sks, PNG).json()["gorsel_url"]  # SKS de yükleyebilir
    assert list(gorsel_deposu.dosyalar) == [url]
    r = client.patch(f"{API}/events/{e.id}", headers=auth(muzik), json={"baslik": "Kış Konseri", "gorsel_url": "https://kotu.example.com/x.png"})
    assert r.json()["gorsel_url"] == url  # adres yalnızca yükleme ucundan değişir


def test_etkinlik_ya_da_topluluk_silinince_fotograf_da_silinir(client, event_repo, gorsel_deposu, muzik, sks):
    a, b = etkinlik(event_repo, muzik, "A"), etkinlik(event_repo, muzik, "B")
    yukle(client, a, muzik), yukle(client, b, muzik)
    assert client.delete(f"{API}/events/{a.id}", headers=auth(muzik)).status_code == 204
    assert len(gorsel_deposu.dosyalar) == 1
    assert client.delete(f"{API}/sks/communities/{muzik.id}", headers=auth(sks)).status_code == 204
    assert gorsel_deposu.dosyalar == {}


def test_yetkisiz_yukleme_reddedilir(client, event_repo, gorsel_deposu, muzik, tiyatro, ogrenci):
    e = etkinlik(event_repo, muzik, "Konser")
    assert yukle(client, e).status_code == 401
    assert yukle(client, e, ogrenci).status_code == 403
    assert yukle(client, e, tiyatro).status_code == 403
    assert yukle(client, etkinlik(event_repo, muzik, "Eski", gun=-5), muzik).status_code == 409
    assert gorsel_deposu.dosyalar == {}


@pytest.mark.parametrize("icerik,mesaj", [
    (b"", "boş"), (b"%PDF-1.4", "JPG, PNG ya da WEBP"), (b"<svg onload=alert(1)>", "JPG, PNG ya da WEBP"),
    (JPG + b"0" * (3 * 1024 * 1024), "en fazla 3 MB"),
])
def test_gecersiz_dosya_reddedilir(client, event_repo, gorsel_deposu, muzik, icerik, mesaj):
    r = yukle(client, etkinlik(event_repo, muzik, "Konser"), muzik, icerik)
    assert r.status_code == 422
    assert mesaj in r.json()["detail"]
    assert gorsel_deposu.dosyalar == {}


def test_anahtar_yoksa_yalnizca_yukleme_kapali(client, event_repo, muzik, monkeypatch):
    monkeypatch.setattr(gorseller, "get_settings", lambda: Settings(_env_file=None, supabase_url="", supabase_service_key=""))
    app.dependency_overrides[get_gorsel_deposu] = get_gorsel_deposu.__wrapped__
    e = etkinlik(event_repo, muzik, "Konser")
    assert yukle(client, e, muzik).status_code == 503
    assert client.get(f"{API}/events").status_code == 200
    assert client.delete(f"{API}/events/{e.id}", headers=auth(muzik)).status_code == 204


def test_storage_hatasinda_etkinlik_degismez(client, event_repo, gorsel_deposu, muzik, monkeypatch):
    def hata(*_):
        raise DepolamaHatasi

    monkeypatch.setattr(gorsel_deposu, "yukle", hata)
    e = etkinlik(event_repo, muzik, "Konser")
    assert yukle(client, e, muzik).status_code == 502
    assert event_repo.get(e.id).gorsel_url is None


def test_storage_istekleri():
    istekler = []

    def yanit(istek):
        istekler.append(istek)
        return httpx.Response(200 if len(istekler) < 3 else 500)

    depo = SupabaseGorselDeposu("https://ornek.supabase.co/", "gizli", httpx.Client(transport=httpx.MockTransport(yanit)))
    url = depo.yukle(PNG, "image/png")
    ad = url.removeprefix("https://ornek.supabase.co/storage/v1/object/public/etkinlik-gorselleri/")
    assert len(ad) == 36 and ad.endswith(".png")  # rastgele ad
    depo.sil(url)
    depo.sil("https://baska.example.com/x.png")  # bizim olmayan adrese istek gitmez
    assert [(i.method, str(i.url)) for i in istekler] == [
        (m, f"https://ornek.supabase.co/storage/v1/object/etkinlik-gorselleri/{ad}") for m in ("POST", "DELETE")
    ]
    assert istekler[0].headers["authorization"] == "Bearer gizli"
    assert istekler[0].headers["content-type"] == "image/png"
    with pytest.raises(DepolamaHatasi):
        depo.yukle(JPG, "image/jpeg")


def test_anahtar_ayarlarda_gorunmez():
    assert "cok-gizli" not in repr(Settings(_env_file=None, supabase_service_key="cok-gizli"))


# --- Topluluk fotoğrafı (UNI-72) ---

def topluluk_yukle(client, user=None, icerik=JPG):
    return client.post(f"{API}/communities/me/image", headers=auth(user) if user else None, files={"gorsel": ("foto.jpg", icerik, "image/jpeg")})


def test_topluluk_kendi_fotografini_yukler_degistirir_kaldirir(client, gorsel_deposu, topluluk_gorsel_deposu, muzik):
    ilk = topluluk_yukle(client, muzik).json()["logo_url"]
    assert topluluk_gorsel_deposu.dosyalar == {ilk: (JPG, "image/jpeg")}
    assert gorsel_deposu.dosyalar == {}  # etkinlik klasörüne karışmaz
    assert client.get(f"{API}/communities/{muzik.id}").json()["logo_url"] == ilk

    url = topluluk_yukle(client, muzik, PNG).json()["logo_url"]
    assert list(topluluk_gorsel_deposu.dosyalar) == [url]  # eskisi silindi
    # Profil kaydı fotoğrafı değiştirmez.
    assert client.patch(f"{API}/communities/me", headers=auth(muzik), json={"aciklama": "Yeni"}).json()["logo_url"] == url
    assert list(topluluk_gorsel_deposu.dosyalar) == [url]
    assert client.patch(f"{API}/communities/me", headers=auth(muzik), json={"logo_url": None}).json()["logo_url"] is None
    assert topluluk_gorsel_deposu.dosyalar == {}


def test_baska_toplulugun_fotografi_silinemez(client, topluluk_gorsel_deposu, muzik, tiyatro):
    url = topluluk_yukle(client, muzik).json()["logo_url"]
    client.patch(f"{API}/communities/me", headers=auth(tiyatro), json={"logo_url": url})
    client.patch(f"{API}/communities/me", headers=auth(tiyatro), json={"logo_url": None})
    assert url in topluluk_gorsel_deposu.dosyalar


def test_topluluk_silinince_fotografi_da_silinir(client, topluluk_gorsel_deposu, muzik, sks):
    topluluk_yukle(client, muzik)
    assert client.delete(f"{API}/sks/communities/{muzik.id}", headers=auth(sks)).status_code == 204
    assert topluluk_gorsel_deposu.dosyalar == {}


def test_topluluk_fotografi_yetki_ve_dosya_kurallari(client, repo, topluluk_gorsel_deposu, muzik, ogrenci, sks):
    assert topluluk_yukle(client).status_code == 401
    assert topluluk_yukle(client, ogrenci).status_code == 403
    assert topluluk_yukle(client, sks).status_code == 403
    assert topluluk_yukle(client, muzik, b"%PDF-1.4").status_code == 422
    repo.update(replace(muzik, onay_durumu=OnayDurumu.BEKLIYOR))
    assert topluluk_yukle(client, muzik).status_code == 403
    assert topluluk_gorsel_deposu.dosyalar == {}


def test_klasorler_ayri(monkeypatch):
    monkeypatch.setattr(gorseller, "get_settings", lambda: Settings(_env_file=None, supabase_url="https://ornek.supabase.co", supabase_service_key="x"))
    assert get_gorsel_deposu.__wrapped__()._acik.endswith("/public/etkinlik-gorselleri/")
    assert gorseller.get_topluluk_gorsel_deposu.__wrapped__()._acik.endswith("/public/topluluk-gorselleri/")
