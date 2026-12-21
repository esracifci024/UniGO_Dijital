from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi import Depends

from app.api.deps import require_roles
from app.core.config import get_settings
from app.core.security import hash_password
from app.main import app
from app.models.user import OnayDurumu, Rol, User

API = "/api/v1/auth"

OGRENCI = {
    "ad_soyad": "Ayşe Yılmaz",
    "eposta": "ayse.yilmaz@ogr.deu.edu.tr",
    "sifre": "guclu1234",
    "bolum": "Yönetim Bilişim Sistemleri",
    "sinif": "3",
    "ilgi_alanlari": ["yazılım", "müzik"],
}
TOPLULUK = {"topluluk_adi": "Müzik Topluluğu", "eposta": "muzik@deu.edu.tr", "sifre": "nota2026a"}
BELGE = {"belge": ("tuzuk.pdf", b"%PDF-1.4 deneme", "application/pdf")}


# Rol kontrolünü denemek için yalnızca testlerde kullanılan uç nokta
@app.get("/_test/sks-only")
def _sks_only(user: User = Depends(require_roles(Rol.SKS))):
    return {"ok": True, "rol": user.rol}


def giris(client, eposta, sifre):
    return client.post(f"{API}/login", json={"eposta": eposta, "sifre": sifre})


def token_al(client, eposta, sifre):
    r = giris(client, eposta, sifre)
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


# --- Kayıt ---

def test_ogrenci_kaydi_basarili_ve_parola_hashli(client, repo):
    r = client.post(f"{API}/register/student", json=OGRENCI)
    assert r.status_code == 201
    body = r.json()
    assert body["rol"] == "ogrenci"
    assert body["onay_durumu"] == "onaylandi"
    assert body["ad"] == "Ayşe Yılmaz"
    assert "sifre" not in body and "sifre_hash" not in body
    saklanan = repo.get_by_email(OGRENCI["eposta"])
    assert saklanan.sifre_hash != OGRENCI["sifre"]
    assert saklanan.sifre_hash.startswith("$argon2")


def test_ayni_eposta_iki_kez_kayit_olamaz_buyuk_kucuk_harf_farki_dahil(client):
    assert client.post(f"{API}/register/student", json=OGRENCI).status_code == 201
    tekrar = {**OGRENCI, "eposta": OGRENCI["eposta"].upper()}
    r = client.post(f"{API}/register/student", json=tekrar)
    assert r.status_code == 409


@pytest.mark.parametrize("sifre", ["kisa1", "sadeceharfler", "12345678", ""])
def test_zayif_parola_reddedilir(client, sifre):
    r = client.post(f"{API}/register/student", json={**OGRENCI, "sifre": sifre})
    assert r.status_code == 422


def test_gmail_ile_kayit_olunabilir(client):
    r = client.post(f"{API}/register/student", json={**OGRENCI, "eposta": "Ayse.Yilmaz@Gmail.com"})
    assert r.status_code == 201
    assert r.json()["eposta"] == "ayse.yilmaz@gmail.com"


def test_izinsiz_alan_adi_turkce_mesajla_reddedilir(client):
    r = client.post(f"{API}/register/student", json={**OGRENCI, "eposta": "ayse@yahoo.com"})
    assert r.status_code == 422
    body = r.json()
    assert body["detail"].startswith("Yalnızca şu alan adlarındaki")
    assert "Value error" not in body["detail"]
    assert body["hatalar"][0]["alan"] == "eposta"


def test_zayif_parola_mesaji_turkce(client):
    r = client.post(f"{API}/register/student", json={**OGRENCI, "sifre": "kisa1"})
    assert r.json()["detail"] == "Parola en az 8 karakter olmalı ve en az bir harf ile bir rakam içermeli."


def test_kisa_ad_soyad_mesaji_turkce(client):
    r = client.post(f"{API}/register/student", json={**OGRENCI, "ad_soyad": "A"})
    assert r.json()["detail"] == "Ad soyad en az 2 karakter olmalı."


@pytest.mark.parametrize("eksik", ["ad_soyad", "eposta", "sifre", "bolum", "sinif"])
def test_eksik_alan_reddedilir(client, eksik):
    govde = {k: v for k, v in OGRENCI.items() if k != eksik}
    assert client.post(f"{API}/register/student", json=govde).status_code == 422


@pytest.mark.parametrize("sinif", [0, 7, -1, "hazirlik", "", None])
def test_gecersiz_sinif_reddedilir(client, sinif):
    assert client.post(f"{API}/register/student", json={**OGRENCI, "sinif": sinif}).status_code == 422


@pytest.mark.parametrize("sinif", ["Hazırlık", "1", "2", "3", "4", "5", "6", "Yüksek Lisans"])
def test_siniflar_secenek_adiyla_kabul_edilir(client, sinif):
    r = client.post(f"{API}/register/student", json={**OGRENCI, "sinif": sinif})
    assert r.status_code == 201
    assert r.json()["sinif"] == sinif


def test_sinif_sayi_olarak_da_gonderilebilir(client):
    assert client.post(f"{API}/register/student", json={**OGRENCI, "sinif": 5}).json()["sinif"] == "5"


# --- Giriş ---

def test_ogrenci_giris_yapar_ve_kendi_bilgilerini_gorur(client):
    client.post(f"{API}/register/student", json=OGRENCI)
    r = giris(client, OGRENCI["eposta"], OGRENCI["sifre"])
    assert r.status_code == 200
    body = r.json()
    assert body["token_type"] == "bearer"
    assert body["kullanici"]["rol"] == "ogrenci"

    me = client.get(f"{API}/me", headers=auth(body["access_token"]))
    assert me.status_code == 200
    assert me.json()["eposta"] == OGRENCI["eposta"]
    assert me.json()["ilgi_alanlari"] == ["yazılım", "müzik"]


def test_hatali_parola_ve_olmayan_kullanici_ayni_mesaji_alir(client):
    client.post(f"{API}/register/student", json=OGRENCI)
    yanlis_parola = giris(client, OGRENCI["eposta"], "yanlis1234")
    olmayan = giris(client, "kimse@ogr.deu.edu.tr", "yanlis1234")
    assert yanlis_parola.status_code == olmayan.status_code == 401
    assert yanlis_parola.json() == olmayan.json()


def test_eksik_giris_alani_422(client):
    assert client.post(f"{API}/login", json={"eposta": OGRENCI["eposta"]}).status_code == 422


@pytest.mark.parametrize(
    ("govde", "mesaj"),
    [
        ({"sifre": "x"}, "E-posta alanı zorunludur."),
        ({"eposta": OGRENCI["eposta"]}, "Parola alanı zorunludur."),
        ({"eposta": "ayse", "sifre": "x"}, "Geçerli bir e-posta adresi girin."),
        ({"eposta": "ayse@", "sifre": "x"}, "Geçerli bir e-posta adresi girin."),
        ({"eposta": OGRENCI["eposta"], "sifre": ""}, "Parola boş bırakılamaz."),
    ],
)
def test_giris_ekrani_hatalari_turkce(client, govde, mesaj):
    r = client.post(f"{API}/login", json=govde)
    assert r.status_code == 422
    assert r.json()["detail"] == mesaj


def test_bozuk_json_turkce_mesaj(client):
    r = client.post(f"{API}/login", content="{bozuk", headers={"Content-Type": "application/json"})
    assert r.status_code == 422
    assert r.json()["detail"] == "İstek gövdesi geçerli bir JSON değil."


def test_bos_bolum_reddedilir(client):
    r = client.post(f"{API}/register/student", json={**OGRENCI, "bolum": "   "})
    assert r.status_code == 422
    assert r.json()["hatalar"][0]["alan"] == "bolum"


# --- Topluluk belgesi (UNI-59) ---

def test_belgesiz_topluluk_kaydi_reddedilir(client, repo):
    r = client.post(f"{API}/register/community", data=TOPLULUK)
    assert r.status_code == 422
    assert r.json()["hatalar"] == [{"alan": "belge", "mesaj": "Topluluk belgesi alanı zorunludur."}]
    assert repo.get_by_email(TOPLULUK["eposta"]) is None


@pytest.mark.parametrize("icerik,mesaj", [
    (b"", "boş"),
    (b"MZ zararli.exe", "PDF, JPG ya da PNG"),
    (b"<html><script>alert(1)</script>", "PDF, JPG ya da PNG"),
    (b"%PDF-" + b"0" * (5 * 1024 * 1024), "en fazla 5 MB"),
])
def test_gecersiz_belge_reddedilir(client, repo, icerik, mesaj):
    # Uzantı ve bildirilen tür PDF olsa da içerik denetlenir.
    r = client.post(f"{API}/register/community", data=TOPLULUK, files={"belge": ("tuzuk.pdf", icerik, "application/pdf")})
    assert r.status_code == 422
    assert mesaj in r.json()["detail"]
    assert repo.get_by_email(TOPLULUK["eposta"]) is None


def test_belge_kaydedilemezse_hesap_da_olusmaz(client, repo, belge_repo, monkeypatch):
    def hata(*_):
        raise RuntimeError("depo yazılamadı")

    monkeypatch.setattr(belge_repo, "ekle", hata)
    with pytest.raises(RuntimeError):
        client.post(f"{API}/register/community", data=TOPLULUK, files=BELGE)
    assert repo.get_by_email(TOPLULUK["eposta"]) is None


# --- Topluluk onayı ---

def test_topluluk_onay_beklerken_giris_yapamaz(client):
    r = client.post(f"{API}/register/community", data=TOPLULUK, files=BELGE)
    assert r.status_code == 201
    assert r.json()["onay_durumu"] == "bekliyor"
    g = giris(client, TOPLULUK["eposta"], TOPLULUK["sifre"])
    assert g.status_code == 403
    assert "onay" in g.json()["detail"]


def test_onaylanan_topluluk_giris_yapar(client, repo):
    client.post(f"{API}/register/community", data=TOPLULUK, files=BELGE)
    repo.get_by_email(TOPLULUK["eposta"]).onay_durumu = OnayDurumu.ONAYLANDI
    token = token_al(client, TOPLULUK["eposta"], TOPLULUK["sifre"])
    assert client.get(f"{API}/me", headers=auth(token)).json()["rol"] == "topluluk"


def test_reddedilen_topluluk_giris_yapamaz(client, repo):
    client.post(f"{API}/register/community", data=TOPLULUK, files=BELGE)
    repo.get_by_email(TOPLULUK["eposta"]).onay_durumu = OnayDurumu.REDDEDILDI
    assert giris(client, TOPLULUK["eposta"], TOPLULUK["sifre"]).status_code == 403


# --- Belirteç ve rol kontrolü ---

def test_belirtecsiz_istek_401(client):
    r = client.get(f"{API}/me")
    assert r.status_code == 401
    assert r.headers["www-authenticate"] == "Bearer"


def test_bozuk_belirtec_401(client):
    assert client.get(f"{API}/me", headers=auth("bozuk.belirtec.degeri")).status_code == 401


def test_suresi_dolmus_belirtec_401(client, repo):
    user = repo.add(User(eposta="a@ogr.deu.edu.tr", sifre_hash=hash_password("x1234567"), rol=Rol.OGRENCI, ad="A"))
    s = get_settings()
    eski = jwt.encode(
        {"sub": str(user.id), "rol": "ogrenci", "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        s.jwt_secret_key, algorithm=s.jwt_algorithm,
    )
    assert client.get(f"{API}/me", headers=auth(eski)).status_code == 401


def test_baska_anahtarla_imzali_belirtec_401(client, repo):
    user = repo.add(User(eposta="b@ogr.deu.edu.tr", sifre_hash=hash_password("x1234567"), rol=Rol.SKS, ad="B"))
    sahte = jwt.encode(
        {"sub": str(user.id), "rol": "sks", "exp": datetime.now(timezone.utc) + timedelta(hours=1)},
        "baska-bir-anahtar", algorithm="HS256",
    )
    assert client.get(f"{API}/me", headers=auth(sahte)).status_code == 401


def test_rol_kontrolu_ogrenciyi_sks_ucundan_engeller(client, repo):
    client.post(f"{API}/register/student", json=OGRENCI)
    ogrenci_token = token_al(client, OGRENCI["eposta"], OGRENCI["sifre"])
    assert client.get("/_test/sks-only", headers=auth(ogrenci_token)).status_code == 403

    repo.add(User(eposta="sks@deu.edu.tr", sifre_hash=hash_password("sks12345"), rol=Rol.SKS, ad="SKS Birimi"))
    sks_token = token_al(client, "sks@deu.edu.tr", "sks12345")
    r = client.get("/_test/sks-only", headers=auth(sks_token))
    assert r.status_code == 200 and r.json()["rol"] == "sks"


def test_cikis_gecerli_belirtecle_204(client):
    client.post(f"{API}/register/student", json=OGRENCI)
    token = token_al(client, OGRENCI["eposta"], OGRENCI["sifre"])
    assert client.post(f"{API}/logout", headers=auth(token)).status_code == 204
    assert client.post(f"{API}/logout").status_code == 401
