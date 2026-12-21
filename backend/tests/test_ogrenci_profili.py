"""Öğrencinin profilini güncellemesi (UNI-66)."""

import pytest

from tests.test_events import API, auth, muzik, ogrenci, sks  # noqa: F401  (fixture'lar)

ME = f"{API}/students/me"


def test_ogrenci_profilini_gunceller(client, ogrenci):
    r = client.patch(ME, headers=auth(ogrenci), json={"bolum": " İktisat ", "sinif": "2", "ilgi_alanlari": ["Müzik", "Yapay Zeka"]})
    assert r.status_code == 200
    ben = client.get(f"{API}/auth/me", headers=auth(ogrenci)).json()
    assert ben == r.json()
    assert (ben["ad"], ben["bolum"], ben["sinif"], ben["ilgi_alanlari"]) == ("Ayşe Yılmaz", "İktisat", "2", ["Müzik", "Yapay Zeka"])

    # Gönderilmeyen alanlar değişmez; e-posta ve rol buradan değiştirilemez.
    r = client.patch(ME, headers=auth(ogrenci), json={"ad": "Ayşe Kaya", "eposta": "x@deu.edu.tr", "rol": "sks"}).json()
    assert (r["ad"], r["bolum"], r["eposta"], r["rol"]) == ("Ayşe Kaya", "İktisat", ogrenci.eposta, "ogrenci")

    assert client.patch(ME, headers=auth(ogrenci), json={"sinif": "Hazırlık"}).json()["sinif"] == "Hazırlık"


@pytest.mark.parametrize("govde", [{"ad": " "}, {"bolum": ""}, {"bolum": None}, {"sinif": None}, {"sinif": 9}, {"ilgi_alanlari": ["x" * 51]}, {"ilgi_alanlari": ["x"] * 21}])
def test_gecersiz_profil_reddedilir(client, ogrenci, govde):
    assert client.patch(ME, headers=auth(ogrenci), json=govde).status_code == 422


def test_yalnizca_ogrenci(client, muzik, sks):
    assert client.patch(ME, json={"sinif": 2}).status_code == 401
    for user in (muzik, sks):
        assert client.patch(ME, headers=auth(user), json={"sinif": 2}).status_code == 403
