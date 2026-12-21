import csv
import io
from dataclasses import replace
from datetime import timedelta

import pytest

from app.models.user import OnayDurumu, Rol
from tests.conftest import SIMDI
from tests.test_events import auth, etkinlik, hesap

API = "/api/v1/sks"
BELGE = b"%PDF-1.4 satranc tuzugu"


@pytest.fixture
def sks(repo):
    return hesap(repo, Rol.SKS, "SKS Birimi")


@pytest.fixture
def basvuru(client):
    """Kayıt ekranından gelen gerçek bir topluluk başvurusu."""
    r = client.post("/api/v1/auth/register/community", data={
        "topluluk_adi": "Satranç Kulübü", "eposta": "satranc@deu.edu.tr", "sifre": "sah2026mat",
    }, files={"belge": ("../Kulüp Tüzüğü.pdf", BELGE, "text/html")})
    assert r.status_code == 201
    return r.json()


def giris(client):
    return client.post("/api/v1/auth/login", json={"eposta": "satranc@deu.edu.tr", "sifre": "sah2026mat"})


# --- Yetki ---

@pytest.mark.parametrize("yol", ["/communities", "/summary", "/reports/events.csv", "/reports/communities.csv"])
def test_sks_uclari_yalnizca_sks_ye_acik(client, repo, yol):
    ogrenci = hesap(repo, Rol.OGRENCI, "Ayşe Yılmaz")
    topluluk = hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")
    assert client.get(API + yol).status_code == 401
    assert client.get(API + yol, headers=auth(ogrenci)).status_code == 403
    assert client.get(API + yol, headers=auth(topluluk)).status_code == 403


def test_yetkisiz_onay_denemesi_kaydi_degistirmez(client, repo, event_repo, basvuru):
    ogrenci = hesap(repo, Rol.OGRENCI, "Ayşe Yılmaz")
    assert client.post(f"{API}/communities/{basvuru['id']}/approve", headers=auth(ogrenci)).status_code == 403
    assert repo.get_by_id(basvuru["id"]).onay_durumu == OnayDurumu.BEKLIYOR


# --- Topluluk başvuruları ---

def test_bekleyen_basvurular_listelenir_ve_detay_gorulur(client, repo, sks, basvuru):
    hesap(repo, Rol.TOPLULUK, "Onaylı Topluluk")
    r = client.get(f"{API}/communities", headers=auth(sks))
    assert [b["ad"] for b in r.json()] == ["Satranç Kulübü"]
    detay = client.get(f"{API}/communities/{basvuru['id']}", headers=auth(sks)).json()
    assert detay["eposta"] == "satranc@deu.edu.tr"
    assert detay["aciklama"] is None
    assert detay["belge_adi"] == r.json()[0]["belge_adi"] == "Kulüp Tüzüğü.pdf"  # klasör yolu atılır
    assert detay["onay_durumu"] == "bekliyor"
    hepsi = client.get(f"{API}/communities", params={"onay_durumu": "onaylandi"}, headers=auth(sks)).json()
    assert [b["ad"] for b in hepsi] == ["Onaylı Topluluk"]


def test_belgeyi_yalnizca_sks_acar(client, repo, sks, basvuru):
    yol = f"{API}/communities/{basvuru['id']}/document"
    r = client.get(yol, headers=auth(sks))
    assert r.status_code == 200
    assert r.content == BELGE
    assert r.headers["content-type"] == "application/pdf"  # gönderilen türe değil içeriğe bakılır
    assert r.headers["x-content-type-options"] == "nosniff"
    assert client.get(yol).status_code == 401
    assert client.get(yol, headers=auth(hesap(repo, Rol.OGRENCI, "Ayşe Yılmaz"))).status_code == 403
    assert client.get(yol, headers=auth(hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu"))).status_code == 403


def test_belgesi_olmayan_eski_topluluk(client, repo, sks):
    eski = hesap(repo, Rol.TOPLULUK, "Eski Topluluk")
    assert client.get(f"{API}/communities/{eski.id}", headers=auth(sks)).json()["belge_adi"] is None
    assert client.get(f"{API}/communities/{eski.id}/document", headers=auth(sks)).status_code == 404


def test_topluluk_silinince_belgesi_de_silinir(client, sks, basvuru, belge_repo):
    assert client.delete(f"{API}/communities/{basvuru['id']}", headers=auth(sks)).status_code == 204
    assert belge_repo.getir(basvuru["id"]) is None


def test_tum_topluluklar_etkinlik_sayisiyla_listelenir(client, repo, event_repo, sks, basvuru):
    muzik = hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")
    muzik = repo.update(replace(muzik, basvuru_url="https://forms.example.com/muzik"))
    etkinlik(event_repo, muzik, "Konser", gun=3)
    etkinlik(event_repo, muzik, "Kaldırılan", gun=4, onay=OnayDurumu.REDDEDILDI)
    red = hesap(repo, Rol.TOPLULUK, "Reddedilen Kulüp")
    repo.update(replace(red, onay_durumu=OnayDurumu.REDDEDILDI))

    tumu = {t["ad"]: t for t in client.get(f"{API}/communities", params={"tumu": "true"}, headers=auth(sks)).json()}
    assert set(tumu) == {"Satranç Kulübü", "Müzik Topluluğu", "Reddedilen Kulüp"}
    assert tumu["Müzik Topluluğu"]["etkinlik_sayisi"] == 2
    assert tumu["Müzik Topluluğu"]["basvuru_url"] == "https://forms.example.com/muzik"
    assert tumu["Satranç Kulübü"]["etkinlik_sayisi"] == 0
    tek = client.get(f"{API}/communities/{muzik.id}", headers=auth(sks)).json()
    assert tek["etkinlik_sayisi"] == 2


def test_onaylanan_topluluk_giris_yapar_ve_etkinlik_olusturur(client, sks, basvuru):
    assert giris(client).status_code == 403
    r = client.post(f"{API}/communities/{basvuru['id']}/approve", headers=auth(sks))
    assert r.status_code == 200
    assert r.json()["onay_durumu"] == "onaylandi"

    token = giris(client).json()["access_token"]
    yeni = {"baslik": "Bahar Turnuvası", "kategori": "Etkinlik", "baslangic": "2026-12-20T10:00", "konum_adi": "Tınaztepe Kampüsü"}
    assert client.post("/api/v1/events", json=yeni, headers={"Authorization": f"Bearer {token}"}).status_code == 201
    assert client.post(f"{API}/communities/{basvuru['id']}/approve", headers=auth(sks)).status_code == 409


def test_reddedilen_topluluk_aciklamayi_gorur(client, sks, basvuru):
    r = client.post(f"{API}/communities/{basvuru['id']}/reject", json={"aciklama": "Danışman onayı eksik."}, headers=auth(sks))
    assert r.status_code == 200
    assert r.json()["red_aciklamasi"] == "Danışman onayı eksik."
    yanit = giris(client)
    assert yanit.status_code == 403
    assert yanit.json()["detail"] == "Topluluk hesabınız SKS tarafından onaylanmadı. Açıklama: Danışman onayı eksik."


def test_ret_aciklamasi_zorunlu(client, sks, basvuru):
    r = client.post(f"{API}/communities/{basvuru['id']}/reject", json={}, headers=auth(sks))
    assert r.status_code == 422
    assert r.json()["detail"] == "Açıklama alanı zorunludur."
    r = client.post(f"{API}/communities/{basvuru['id']}/reject", json={"aciklama": "  "}, headers=auth(sks))
    assert r.json()["detail"] == "Açıklama en az 3 karakter olmalı."


def test_topluluk_olmayan_hesap_onaylanamaz(client, repo, sks):
    ogrenci = hesap(repo, Rol.OGRENCI, "Ayşe Yılmaz")
    assert client.post(f"{API}/communities/{ogrenci.id}/approve", headers=auth(sks)).status_code == 404
    assert client.post(f"{API}/communities/999/approve", headers=auth(sks)).status_code == 404


def test_onayi_geri_alinan_toplulugun_etkinlikleri_gizlenir(client, repo, event_repo, sks):
    muzik = hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")
    e = etkinlik(event_repo, muzik, "Konser")
    assert len(client.get("/api/v1/events").json()) == 1
    client.post(f"{API}/communities/{muzik.id}/reject", json={"aciklama": "Kurallara aykırı paylaşım."}, headers=auth(sks))
    assert client.get("/api/v1/events").json() == []
    assert client.get(f"/api/v1/events/{e.id}").status_code == 404
    assert client.get(f"/api/v1/events/{e.id}", headers=auth(sks)).status_code == 200


def test_topluluk_etkinlikleriyle_birlikte_silinir(client, repo, event_repo, sks, basvuru):
    tiyatro = hesap(repo, Rol.TOPLULUK, "Tiyatro Topluluğu")
    kalan = etkinlik(event_repo, tiyatro, "Oyun")
    yol = f"{API}/communities/{basvuru['id']}"
    client.post(f"{yol}/approve", headers=auth(sks))
    silinen = etkinlik(event_repo, repo.get_by_id(basvuru["id"]), "Turnuva")
    oturum = auth(repo.get_by_id(basvuru["id"]))

    assert client.delete(yol, headers=auth(sks)).status_code == 204
    assert repo.get_by_id(basvuru["id"]) is None
    assert event_repo.get(silinen.id) is None
    assert event_repo.get(kalan.id) is not None  # başka topluluğun etkinliğine dokunulmaz
    assert client.get("/api/v1/events/mine", headers=oturum).status_code == 401  # açık oturumu geçersiz olur
    assert giris(client).status_code == 401
    assert client.delete(yol, headers=auth(sks)).status_code == 404


def test_topluluk_silme_yetkisi_ve_kapsami(client, repo, sks):
    ogrenci = hesap(repo, Rol.OGRENCI, "Ayşe Yılmaz")
    muzik = hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")
    yol = f"{API}/communities/{muzik.id}"
    assert client.delete(yol).status_code == 401
    assert client.delete(yol, headers=auth(ogrenci)).status_code == 403
    assert client.delete(yol, headers=auth(muzik)).status_code == 403
    assert repo.get_by_id(muzik.id) is not None
    # Yalnızca topluluklar silinir; öğrenci ya da SKS hesabı bu uçla silinemez.
    for hesap_ in (ogrenci, sks):
        assert client.delete(f"{API}/communities/{hesap_.id}", headers=auth(sks)).status_code == 404
        assert repo.get_by_id(hesap_.id) is not None


# --- Etkinlik onayı ---

def test_eski_bekleyen_etkinlik_yayinlaninca_herkese_gorunur(client, repo, event_repo, sks):
    muzik = hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")
    e = etkinlik(event_repo, muzik, "Konser", onay=OnayDurumu.BEKLIYOR)  # yeni akıştan önce eklenmiş kayıt
    bekleyenler = client.get("/api/v1/events", params={"onay_durumu": "bekliyor"}, headers=auth(sks)).json()
    assert [b["baslik"] for b in bekleyenler] == ["Konser"]

    r = client.post(f"{API}/events/{e.id}/approve", headers=auth(sks))
    assert r.status_code == 200 and r.json()["onay_durumu"] == "onaylandi"
    assert [x["baslik"] for x in client.get("/api/v1/events").json()] == ["Konser"]
    assert client.post(f"{API}/events/{e.id}/approve", headers=auth(sks)).status_code == 409


def test_sks_etkinligi_yayindan_kaldirir_ve_yeniden_yayinlar(client, repo, event_repo, sks):
    muzik = hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")
    e = etkinlik(event_repo, muzik, "Konser")
    r = client.post(f"{API}/events/{e.id}/reject", json={"aciklama": "Salon o gün dolu."}, headers=auth(sks))
    assert r.status_code == 200
    assert client.get("/api/v1/events").json() == []
    benim = client.get("/api/v1/events/mine", headers=auth(muzik)).json()[0]
    assert benim["onay_durumu"] == "reddedildi"
    assert benim["red_aciklamasi"] == "Salon o gün dolu."
    assert client.post(f"{API}/events/{e.id}/reject", json={"aciklama": "Tekrar."}, headers=auth(sks)).status_code == 409

    # Topluluğun düzenlemesi etkinliği kendiliğinden yayına almaz; SKS yeniden yayınlar
    client.patch(f"/api/v1/events/{e.id}", json={"konum_adi": "Dokuzçeşmeler Kampüsü"}, headers=auth(muzik))
    assert client.get("/api/v1/events").json() == []
    r = client.post(f"{API}/events/{e.id}/approve", headers=auth(sks))
    assert r.json()["onay_durumu"] == "onaylandi" and r.json()["red_aciklamasi"] is None
    assert [x["baslik"] for x in client.get("/api/v1/events").json()] == ["Konser"]


def test_tamamlanmis_etkinlik_onaylanamaz(client, repo, event_repo, sks):
    muzik = hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")
    e = etkinlik(event_repo, muzik, gun=-2, onay=OnayDurumu.BEKLIYOR)
    assert client.post(f"{API}/events/{e.id}/approve", headers=auth(sks)).status_code == 409
    assert client.post(f"{API}/events/999/approve", headers=auth(sks)).status_code == 404


# --- Özet ve rapor ---

def test_ozet_sayilari_ve_faaliyet_durumu(client, repo, event_repo, sks, basvuru):
    muzik = hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")
    tiyatro = hesap(repo, Rol.TOPLULUK, "Tiyatro Topluluğu")
    etkinlik(event_repo, muzik, "Konser", gun=3)
    etkinlik(event_repo, muzik, "Eski konser", gun=-10)
    etkinlik(event_repo, muzik, "Taslak", onay=OnayDurumu.BEKLIYOR)
    etkinlik(event_repo, tiyatro, "Çok eski oyun", gun=-200)
    etkinlik(event_repo, tiyatro, "Reddedilen", onay=OnayDurumu.REDDEDILDI)

    o = client.get(f"{API}/summary", headers=auth(sks)).json()
    assert (o["bekleyen_topluluk"], o["onayli_topluluk"]) == (1, 2)
    assert (o["bekleyen_etkinlik"], o["onayli_etkinlik"], o["yaklasan_etkinlik"], o["reddedilen_etkinlik"]) == (1, 3, 1, 1)

    assert sum(k["etkinlik_sayisi"] for k in o["kategoriler"]) == 3  # yalnızca yayındakiler
    assert len(o["kategoriler"]) == 5  # etkinliği olmayan kategoriler de gelir
    assert o["kategoriler"][0]["etkinlik_sayisi"] == 3

    f = {t["ad"]: t for t in o["topluluklar"]}
    assert list(f) == ["Müzik Topluluğu", "Tiyatro Topluluğu", "Satranç Kulübü"]
    assert (f["Müzik Topluluğu"]["toplam_etkinlik"], f["Müzik Topluluğu"]["onayli_etkinlik"], f["Müzik Topluluğu"]["bekleyen_etkinlik"]) == (3, 2, 1)
    assert f["Müzik Topluluğu"]["aktif"] is True
    assert f["Tiyatro Topluluğu"]["aktif"] is False  # son etkinliği 90 günden eski
    assert f["Satranç Kulübü"]["son_etkinlik"] is None


def test_csv_raporu(client, repo, event_repo, sks):
    muzik = hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")
    etkinlik(event_repo, muzik, "Kış Konseri", gun=3, konum_adi="Tınaztepe; Açık Hava")
    etkinlik(event_repo, muzik, "Taslak", gun=5, onay=OnayDurumu.BEKLIYOR)
    etkinlik(event_repo, muzik, "Eski", gun=-10)

    r = client.get(f"{API}/reports/events.csv", headers=auth(sks))
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/csv")
    assert 'filename="etkinlik-raporu-2026-12-07.csv"' in r.headers["content-disposition"]
    assert r.content.startswith("﻿".encode())
    satirlar = list(csv.reader(io.StringIO(r.content.decode("utf-8-sig")), delimiter=";"))
    assert satirlar[0][:3] == ["No", "Başlık", "Kategori"]
    assert [s[1] for s in satirlar[1:]] == ["Eski", "Kış Konseri", "Taslak"]
    konser = satirlar[2]
    assert konser[6] == "Tınaztepe; Açık Hava"  # ayırıcı içeren alan bozulmaz
    assert konser[4] == (SIMDI + timedelta(days=3)).strftime("%d.%m.%Y %H:%M")
    assert konser[8] == "Yayında"
    assert konser[10] == "Açık"
    assert satirlar[0][8:] == ["Yayın durumu", "Kaldırma açıklaması", "Başvurular"]

    filtreli = client.get(f"{API}/reports/events.csv", params={"baslangic": "2026-12-01", "onay_durumu": "onaylandi"}, headers=auth(sks))
    assert [s[1] for s in csv.reader(io.StringIO(filtreli.content.decode("utf-8-sig")), delimiter=";")][1:] == ["Kış Konseri"]
    tiyatro = hesap(repo, Rol.TOPLULUK, "Tiyatro Topluluğu")
    etkinlik(event_repo, tiyatro, "Oyun", gun=4)
    tek = client.get(f"{API}/reports/events.csv", params={"topluluk_id": tiyatro.id}, headers=auth(sks))
    assert [s[1] for s in csv.reader(io.StringIO(tek.content.decode("utf-8-sig")), delimiter=";")][1:] == ["Oyun"]
    hatali = client.get(f"{API}/reports/events.csv", params={"baslangic": "2026-12-10", "bitis": "2026-12-01"}, headers=auth(sks))
    assert hatali.status_code == 422


def test_faaliyet_raporu(client, repo, event_repo, sks, basvuru):
    tiyatro = hesap(repo, Rol.TOPLULUK, "Tiyatro Topluluğu")
    muzik = hesap(repo, Rol.TOPLULUK, "Müzik Topluluğu")
    hesap(repo, Rol.TOPLULUK, "=1+1")  # formül gibi başlayan ad
    etkinlik(event_repo, muzik, "Kış Konseri", gun=3)
    etkinlik(event_repo, muzik, "Eski konser", gun=-10)
    etkinlik(event_repo, muzik, "Kaldırılan", onay=OnayDurumu.REDDEDILDI)
    etkinlik(event_repo, tiyatro, "Çok eski oyun", gun=-200)

    r = client.get(f"{API}/reports/communities.csv", headers=auth(sks))
    assert r.status_code == 200
    assert 'filename="topluluk-faaliyet-raporu-2026-12-07.csv"' in r.headers["content-disposition"]
    tarih = lambda gun: (SIMDI + timedelta(days=gun)).strftime("%d.%m.%Y")
    assert list(csv.reader(io.StringIO(r.content.decode("utf-8-sig")), delimiter=";")) == [
        ["Topluluk", "Yayındaki etkinlik", "Yaklaşan", "Son etkinlik", "Faaliyet"],
        ["Müzik Topluluğu", "2", "1", tarih(3), "Aktif"],
        ["Tiyatro Topluluğu", "1", "0", tarih(-200), "Pasif"],
        ["'=1+1", "0", "0", "", "Pasif"],  # onay bekleyen Satranç Kulübü raporda yok
    ]
