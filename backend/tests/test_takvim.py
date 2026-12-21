"""Takvime kaydetme uç noktaları (UNI-64)."""

from dataclasses import replace

import pytest

from app.models.user import OnayDurumu, Rol
from tests.test_events import API, auth, etkinlik, hesap, muzik, ogrenci, sks  # noqa: F401  (fixture'lar)

TAKVIM = f"{API}/students/me/calendar"


def kaydet(client, e, user):
    return client.post(f"{API}/events/{e.id}/save", headers=auth(user))


def takvim(client, user):
    r = client.get(TAKVIM, headers=auth(user))
    assert r.status_code == 200
    return [e["baslik"] for e in r.json()]


def test_kaydet_listele_kaldir(client, event_repo, muzik, ogrenci):
    gec = etkinlik(event_repo, muzik, "Bahar Konseri", gun=9)
    erken = etkinlik(event_repo, muzik, "Kış Konseri", gun=3)
    etkinlik(event_repo, muzik, "Kaydedilmeyen")
    assert takvim(client, ogrenci) == []

    r = kaydet(client, gec, ogrenci)
    assert r.status_code == 201
    assert r.json() == {"etkinlik_id": gec.id, "yeni_kayit": True, "mesaj": "Takvime kaydedildi."}
    kaydet(client, erken, ogrenci)
    assert takvim(client, ogrenci) == ["Kış Konseri", "Bahar Konseri"]  # tarih sırasıyla

    # Takvim yanıtı etkinlik listesiyle aynı biçimdedir.
    tek = client.get(TAKVIM, headers=auth(ogrenci)).json()[0]
    assert tek == client.get(f"{API}/events/{erken.id}", headers=auth(ogrenci)).json()

    assert client.delete(f"{API}/events/{gec.id}/save", headers=auth(ogrenci)).status_code == 204
    assert takvim(client, ogrenci) == ["Kış Konseri"]
    assert client.delete(f"{API}/events/{gec.id}/save", headers=auth(ogrenci)).status_code == 204  # tekrarı sorun değil


def test_ikinci_kayit_zaten_kayitli_der(client, event_repo, muzik, ogrenci):
    e = etkinlik(event_repo, muzik, "Kış Konseri")
    kaydet(client, e, ogrenci)
    r = kaydet(client, e, ogrenci)
    assert r.status_code == 200
    assert r.json()["yeni_kayit"] is False
    assert "zaten" in r.json()["mesaj"]
    assert takvim(client, ogrenci) == ["Kış Konseri"]


def test_her_ogrenci_kendi_takvimini_gorur(client, repo, event_repo, muzik, ogrenci):
    diger = hesap(repo, Rol.OGRENCI, "Mehmet Demir")
    e = etkinlik(event_repo, muzik, "Kış Konseri")
    kaydet(client, e, ogrenci)
    client.delete(f"{API}/events/{e.id}/save", headers=auth(diger))
    assert takvim(client, ogrenci) == ["Kış Konseri"]
    assert takvim(client, diger) == []


@pytest.mark.parametrize("yontem,yol", [("POST", "/events/1/save"), ("DELETE", "/events/1/save"), ("GET", "/students/me/calendar")])
def test_yalnizca_giris_yapmis_ogrenci(client, event_repo, muzik, sks, yontem, yol):
    etkinlik(event_repo, muzik, "Kış Konseri")
    assert client.request(yontem, API + yol).status_code == 401
    assert client.request(yontem, API + yol, headers=auth(muzik)).status_code == 403
    assert client.request(yontem, API + yol, headers=auth(sks)).status_code == 403


def test_gorunmeyen_etkinlik_kaydedilemez(client, repo, event_repo, muzik, ogrenci):
    kaldirilan = etkinlik(event_repo, muzik, "Kaldırılan", onay=OnayDurumu.REDDEDILDI)
    onaysiz = etkinlik(event_repo, hesap(repo, Rol.TOPLULUK, "Tiyatro Topluluğu", OnayDurumu.REDDEDILDI), "Oyun")
    assert kaydet(client, kaldirilan, ogrenci).status_code == 404
    assert kaydet(client, onaysiz, ogrenci).status_code == 404
    assert client.post(f"{API}/events/999/save", headers=auth(ogrenci)).status_code == 404


def test_sonradan_kaldirilan_ya_da_silinen_etkinlik_takvimde_gorunmez(client, repo, event_repo, muzik, ogrenci):
    konser, prova = etkinlik(event_repo, muzik, "Konser", gun=3), etkinlik(event_repo, muzik, "Prova", gun=4)
    kaydet(client, konser, ogrenci)
    kaydet(client, prova, ogrenci)

    event_repo.update(replace(konser, onay_durumu=OnayDurumu.REDDEDILDI))
    assert takvim(client, ogrenci) == ["Prova"]
    event_repo.update(konser)  # SKS yeniden yayınlarsa kayıt geri gelir
    assert takvim(client, ogrenci) == ["Konser", "Prova"]
    event_repo.delete(prova.id)
    assert takvim(client, ogrenci) == ["Konser"]
    repo.update(replace(muzik, onay_durumu=OnayDurumu.REDDEDILDI))
    assert takvim(client, ogrenci) == []
