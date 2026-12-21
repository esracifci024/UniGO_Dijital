"""Arayüzün kullandığı uç noktalar gerçek Supabase verisiyle (UNI-66).

test_sql_depolar.py ile aynı yöntem: her şey tek işlem içinde çalışır ve sonunda geri alınır,
kalıcı kayıt bırakmaz. DATABASE_URL boşsa atlanır.
"""

from datetime import timedelta
from functools import partial

import pytest
from fastapi.testclient import TestClient

from app.core.zaman import simdi
from app.main import app
from app.models.user import Rol
from app.repositories.belgeler import get_belge_repository
from app.repositories.duyurular import get_duyuru_repository
from app.repositories.events import get_event_repository
from app.repositories.takvim import get_takvim_repository
from app.repositories.users import get_user_repository
from tests.test_events import API, auth
from tests.test_sql_depolar import _eposta, _kullanici, oturum_fabrikasi  # noqa: F401  (DATABASE_URL yoksa burada atlanır)

from app.repositories.sql_depolar import SqlBelgeRepository, SqlEventRepository, SqlTakvimRepository, SqlUserRepository  # noqa: E402
from app.repositories.sql_duyurular import SqlDuyuruRepository  # noqa: E402


@pytest.fixture
def depolar(oturum_fabrikasi):  # noqa: F811
    for bagimlilik, depo in (
        (get_user_repository, SqlUserRepository), (get_event_repository, SqlEventRepository), (get_takvim_repository, SqlTakvimRepository),
        (get_belge_repository, SqlBelgeRepository),
    ):
        app.dependency_overrides[bagimlilik] = partial(depo, oturum_fabrikasi, None)
    app.dependency_overrides[get_duyuru_repository] = partial(SqlDuyuruRepository, oturum_fabrikasi)
    yield SqlUserRepository(oturum_fabrikasi)
    app.dependency_overrides.clear()


def test_basvurudan_takvime_tum_akis(depolar, monkeypatch):
    monkeypatch.setattr("app.schemas.auth._eposta_kontrol", lambda e: e.strip().lower())  # test adresleri için alan adı kuralı kapalı
    client = TestClient(app)  # "with" yok: başlangıç işlemleri (SKS hesabı) gerçek veritabanında çalışmasın

    def iste(yontem, yol, beklenen, user=None, **kw):
        r = client.request(yontem, API + yol, headers=auth(user) if user else None, **kw)
        assert r.status_code == beklenen, f"{yontem} {yol}: {r.status_code} {r.text[:200]}"
        return r

    sks = depolar.add(_kullanici(rol=Rol.SKS, ad="Test SKS"))

    # Topluluk belgeyle başvurur, SKS belgeyi açıp onaylar.
    kimlik = {"eposta": _eposta(), "sifre": "deneme1234"}
    t = iste("POST", "/auth/register/community", 201, data={"topluluk_adi": "Uçtan Uca Topluluğu", **kimlik},
             files={"belge": ("tüzük.pdf", b"%PDF-1.4 deneme", "application/pdf")}).json()
    iste("POST", "/auth/login", 403, json=kimlik)
    assert next(b for b in iste("GET", "/sks/communities?tumu=true", 200, sks).json() if b["id"] == t["id"])["belge_adi"] == "tüzük.pdf"
    assert iste("GET", f"/sks/communities/{t['id']}/document", 200, sks).content == b"%PDF-1.4 deneme"
    iste("POST", f"/sks/communities/{t['id']}/approve", 200, sks)
    iste("POST", "/auth/login", 200, json=kimlik)
    topluluk = depolar.get_by_id(t["id"])

    # Topluluk profilini yazar ve etkinlik ekler; etkinlik herkese görünür.
    iste("PATCH", "/communities/me", 200, topluluk, json={"aciklama": "Deneme"})
    e = iste("POST", "/events", 201, topluluk, json={
        "baslik": "Uçtan Uca Etkinliği", "kategori": "Seminer", "konum_adi": "Tınaztepe", "baslangic": (simdi() + timedelta(days=3)).isoformat(),
    }).json()
    assert e["id"] in {x["id"] for x in iste("GET", "/events", 200).json()}
    assert next(c for c in iste("GET", "/communities", 200).json() if c["id"] == t["id"])["etkinlik_sayisi"] == 1
    assert iste("GET", "/events/mine", 200, topluluk).json()[0]["topluluk"] == "Uçtan Uca Topluluğu"

    # Öğrenci kaydolur, profilini günceller, etkinliği takvimine kaydeder.
    o = iste("POST", "/auth/register/student", 201, json={"ad_soyad": "Test Öğrenci", "eposta": _eposta(), "sifre": "deneme1234", "bolum": "Tıp", "sinif": "Hazırlık"}).json()
    ogrenci = depolar.get_by_id(o["id"])
    iste("PATCH", "/students/me", 200, ogrenci, json={"sinif": "6", "ilgi_alanlari": ["Müzik"]})
    ben = iste("GET", "/auth/me", 200, ogrenci).json()
    assert (ben["bolum"], ben["sinif"], ben["ilgi_alanlari"]) == ("Tıp", "6", ["Müzik"])
    iste("POST", f"/events/{e['id']}/save", 201, ogrenci)
    iste("POST", f"/events/{e['id']}/save", 200, ogrenci)
    assert [x["id"] for x in iste("GET", "/students/me/calendar", 200, ogrenci).json()] == [e["id"]]

    # SKS yayından kaldırır, yeniden yayınlar, raporları alır, topluluğu siler.
    iste("POST", f"/sks/events/{e['id']}/reject", 200, sks, json={"aciklama": "Deneme"})
    iste("GET", f"/events/{e['id']}", 404)
    iste("POST", f"/sks/events/{e['id']}/approve", 200, sks)
    assert iste("GET", "/sks/summary", 200, sks).json()["onayli_topluluk"] >= 1
    for rapor in ("events", "communities"):
        assert "Uçtan Uca Topluluğu" in iste("GET", f"/sks/reports/{rapor}.csv", 200, sks).text
    iste("DELETE", f"/sks/communities/{t['id']}", 204, sks)
    assert iste("GET", "/students/me/calendar", 200, ogrenci).json() == []
    iste("GET", "/duyurular", 200)
