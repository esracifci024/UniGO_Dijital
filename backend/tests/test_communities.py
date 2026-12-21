from app.core.seed import seed_demo_data
from app.models.user import OnayDurumu, Rol
from tests.conftest import SIMDI
from tests.test_events import auth, etkinlik, hesap

API = "/api/v1/communities"


def test_ziyaretci_onayli_topluluklari_ada_gore_gorur(client, repo, event_repo):
    tiyatro = hesap(repo, Rol.TOPLULUK, "Tiyatro Topluluğu")
    muzik = hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")
    hesap(repo, Rol.TOPLULUK, "Bekleyen Topluluk", OnayDurumu.BEKLIYOR)
    hesap(repo, Rol.OGRENCI, "Ayşe Yılmaz")
    etkinlik(event_repo, muzik, "Onaylı")
    etkinlik(event_repo, muzik, "Bekleyen", onay=OnayDurumu.BEKLIYOR)

    r = client.get(API)
    assert r.status_code == 200
    body = r.json()
    assert [t["ad"] for t in body] == ["Müzik Topluluğu", "Tiyatro Topluluğu"]
    assert body[0]["etkinlik_sayisi"] == 1
    assert body[1]["id"] == tiyatro.id
    assert "eposta" not in body[0]


def test_topluluk_adinda_arama(client, repo):
    hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")
    hesap(repo, Rol.TOPLULUK, "İzmir Gezginleri")
    assert [t["ad"] for t in client.get(API, params={"q": "izmir"}).json()] == ["İzmir Gezginleri"]


def test_onay_bekleyen_topluluklari_yalnizca_sks_listeler(client, repo):
    hesap(repo, Rol.TOPLULUK, "Bekleyen Topluluk", OnayDurumu.BEKLIYOR)
    ogrenci = hesap(repo, Rol.OGRENCI, "Ayşe Yılmaz")
    sks = hesap(repo, Rol.SKS, "SKS Birimi")
    assert client.get(API, params={"onay_durumu": "bekliyor"}, headers=auth(ogrenci)).status_code == 403
    r = client.get(API, params={"onay_durumu": "bekliyor"}, headers=auth(sks))
    assert [t["ad"] for t in r.json()] == ["Bekleyen Topluluk"]
    assert r.json()[0]["onay_durumu"] == "bekliyor"


def test_topluluk_profili_onayli_etkinlikleriyle(client, repo, event_repo):
    muzik = hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")
    etkinlik(event_repo, muzik, "Konser")
    etkinlik(event_repo, muzik, "Taslak", onay=OnayDurumu.BEKLIYOR)
    r = client.get(f"{API}/{muzik.id}")
    assert r.status_code == 200
    assert r.json()["ad"] == "Müzik Topluluğu"
    assert [e["baslik"] for e in r.json()["etkinlikler"]] == ["Konser"]


def test_onaysiz_ya_da_topluluk_olmayan_profil_404(client, repo):
    bekleyen = hesap(repo, Rol.TOPLULUK, "Bekleyen Topluluk", OnayDurumu.BEKLIYOR)
    ogrenci = hesap(repo, Rol.OGRENCI, "Ayşe Yılmaz")
    sks = hesap(repo, Rol.SKS, "SKS Birimi")
    assert client.get(f"{API}/{bekleyen.id}").status_code == 404
    assert client.get(f"{API}/{ogrenci.id}").status_code == 404
    assert client.get(f"{API}/{bekleyen.id}", headers=auth(sks)).status_code == 200


def test_topluluk_kendi_profilini_gunceller(client, repo):
    muzik = hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")
    r = client.patch(f"{API}/me", json={"aciklama": "Her cuma prova"}, headers=auth(muzik))
    assert r.status_code == 200
    assert r.json()["aciklama"] == "Her cuma prova"
    assert r.json()["ad"] == "Müzik Topluluğu"
    assert repo.get_by_id(muzik.id).aciklama == "Her cuma prova"


def test_basvuru_baglantisi_eklenir_ve_kaldirilir(client, repo):
    muzik = hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")
    r = client.patch(f"{API}/me", json={"basvuru_url": " https://forms.example.com/muzik-uyelik "}, headers=auth(muzik))
    assert r.status_code == 200
    assert r.json()["basvuru_url"] == "https://forms.example.com/muzik-uyelik"
    assert client.get(f"{API}/{muzik.id}").json()["basvuru_url"] == "https://forms.example.com/muzik-uyelik"

    r = client.patch(f"{API}/me", json={"basvuru_url": "forms.example.com"}, headers=auth(muzik))
    assert r.status_code == 422
    assert r.json()["detail"] == "Bağlantı http:// ya da https:// ile başlamalı."
    assert client.patch(f"{API}/me", json={"basvuru_url": "javascript:alert(1)"}, headers=auth(muzik)).status_code == 422

    r = client.patch(f"{API}/me", json={"basvuru_url": ""}, headers=auth(muzik))
    assert r.json()["basvuru_url"] is None


def test_logo_adresi_eklenir_ve_kaldirilir(client, repo):
    muzik = hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")
    assert client.get(f"{API}/{muzik.id}").json()["logo_url"] is None
    r = client.patch(f"{API}/me", json={"logo_url": "https://ornek.example.com/logo.png"}, headers=auth(muzik))
    assert r.status_code == 200
    assert r.json()["logo_url"] == "https://ornek.example.com/logo.png"
    assert [t["logo_url"] for t in client.get(API).json() if t["id"] == muzik.id] == ["https://ornek.example.com/logo.png"]
    assert client.patch(f"{API}/me", json={"logo_url": "javascript:alert(1)"}, headers=auth(muzik)).status_code == 422
    assert client.patch(f"{API}/me", json={"logo_url": ""}, headers=auth(muzik)).json()["logo_url"] is None


def test_profil_guncelleme_kurallari(client, repo):
    muzik = hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")
    ogrenci = hesap(repo, Rol.OGRENCI, "Ayşe Yılmaz")
    assert client.patch(f"{API}/me", json={"ad": "Yeni"}, headers=auth(ogrenci)).status_code == 403
    assert client.patch(f"{API}/me", json={"ad": None}, headers=auth(muzik)).status_code == 422
    r = client.patch(f"{API}/me", json={"ad": " A "}, headers=auth(muzik))
    assert r.json()["detail"] == "Ad en az 2 karakter olmalı."


def test_demo_verisi_bir_kez_eklenir(client, repo, event_repo):
    assert seed_demo_data(repo, event_repo, SIMDI) == 7
    assert seed_demo_data(repo, event_repo, SIMDI) == 0
    etkinlikler = client.get("/api/v1/events").json()
    assert len(etkinlikler) == 7  # etkinlikler onay beklemeden yayında
    assert {e["durum"] for e in etkinlikler} == {"yaklaşan", "devam ediyor", "tamamlandı"}
    tiyatro = next(e for e in etkinlikler if e["baslik"] == "Tiyatro Gecesi")
    assert tiyatro["basvuru_acik"] is False and tiyatro["katilim_formu_url"] is None
    assert len(client.get(API).json()) == 6
