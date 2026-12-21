"""GET /api/v1/duyurular uç noktasının testleri (bellekteki depo ile)."""

from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.duyuru import Duyuru, DuyuruKategorisi
from app.repositories.duyurular import InMemoryDuyuruRepository, get_duyuru_repository

URL = "/api/v1/duyurular"


@pytest.fixture
def duyuru_client():
    repo = InMemoryDuyuruRepository()
    repo.add(Duyuru("Spor Şenliği", DuyuruKategorisi.SPOR, date(2027, 2, 22), bitis_tarihi=date(2027, 3, 12), one_cikan=True))
    repo.add(Duyuru("Sempozyum", DuyuruKategorisi.EGITIM, date(2027, 5, 12), bitis_tarihi=date(2027, 5, 13), one_cikan=True))
    repo.add(Duyuru("Kongre", DuyuruKategorisi.EGITIM, date(2027, 4, 9), yer="İİBF", kaynak_link="https://ornek.deu.edu.tr"))
    repo.add(Duyuru("Söyleşi", DuyuruKategorisi.KULTUR_SANAT, date(2026, 12, 17)))
    app.dependency_overrides[get_duyuru_repository] = lambda: repo
    yield TestClient(app)
    app.dependency_overrides.clear()


def _basliklar(yanit) -> list[str]:
    assert yanit.status_code == 200
    return [d["baslik"] for d in yanit.json()]


def test_giris_yapmadan_tumu_tarih_sirasiyla_listelenir(duyuru_client):
    assert _basliklar(duyuru_client.get(URL)) == ["Söyleşi", "Spor Şenliği", "Kongre", "Sempozyum"]


def test_one_cikan_filtresi_ust_menu_icin(duyuru_client):
    assert _basliklar(duyuru_client.get(URL, params={"one_cikan": "true"})) == ["Spor Şenliği", "Sempozyum"]
    assert _basliklar(duyuru_client.get(URL, params={"one_cikan": "false"})) == ["Söyleşi", "Kongre"]


def test_kategori_filtresi(duyuru_client):
    assert _basliklar(duyuru_client.get(URL, params={"kategori": "egitim"})) == ["Kongre", "Sempozyum"]


def test_gecersiz_kategori_422(duyuru_client):
    assert duyuru_client.get(URL, params={"kategori": "muzik"}).status_code == 422


def test_tarih_filtresi_bitmemisleri_getirir(duyuru_client):
    # Spor Şenliği 22 Şubat'ta başlar ama 12 Mart'a kadar sürer, bu yüzden 1 Mart'ta hâlâ listelenir.
    assert _basliklar(duyuru_client.get(URL, params={"tarih": "2027-03-01"})) == ["Spor Şenliği", "Kongre", "Sempozyum"]


def test_filtreler_birlikte_calisir(duyuru_client):
    yanit = duyuru_client.get(URL, params={"kategori": "egitim", "one_cikan": "true"})
    assert _basliklar(yanit) == ["Sempozyum"]


def test_yanit_alanlari(duyuru_client):
    kongre = next(d for d in duyuru_client.get(URL).json() if d["baslik"] == "Kongre")
    assert kongre == {
        "id": 3,
        "baslik": "Kongre",
        "kategori": "egitim",
        "aciklama": None,
        "baslangic_tarihi": "2027-04-09",
        "bitis_tarihi": None,
        "yer": "İİBF",
        "duzenleyen": None,
        "kaynak_link": "https://ornek.deu.edu.tr",
        "one_cikan": False,
    }
