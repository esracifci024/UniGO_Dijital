import pytest

from app.core.config import Settings
from app.core.seed import ensure_sks_account
from app.core.security import hash_password
from app.models.user import Rol, User
from app.repositories.users import InMemoryUserRepository

SKS_EPOSTA = "sks@deu.edu.tr"
SKS_PAROLA = "testSks2026"  # yalnızca testlerde kullanılan sahte parola


def ayarlar(**degerler) -> Settings:
    return Settings(_env_file=None, **degerler)


def test_sks_hesabi_olusturulur_ve_tekrar_olusturulmaz():
    repo = InMemoryUserRepository()
    s = ayarlar(sks_email=" SKS@deu.edu.tr ", sks_password=SKS_PAROLA)
    ilk = ensure_sks_account(repo, s)
    assert ilk.eposta == SKS_EPOSTA
    assert ilk.rol == Rol.SKS
    assert ilk.sifre_hash.startswith("$argon2")
    ikinci = ensure_sks_account(repo, s)
    assert ikinci.id == ilk.id


@pytest.mark.parametrize("degerler", [{}, {"sks_email": SKS_EPOSTA}, {"sks_password": SKS_PAROLA}])
def test_eksik_ayarla_hesap_olusturulmaz(degerler):
    repo = InMemoryUserRepository()
    assert ensure_sks_account(repo, ayarlar(**degerler)) is None
    assert repo.get_by_email(SKS_EPOSTA) is None


def test_zayif_sks_parolasi_sunucuyu_durdurur():
    with pytest.raises(RuntimeError, match="SKS_PASSWORD"):
        ensure_sks_account(InMemoryUserRepository(), ayarlar(sks_email=SKS_EPOSTA, sks_password="kisa"))


def test_eposta_baska_rolde_kayitliysa_hata():
    repo = InMemoryUserRepository()
    repo.add(User(eposta=SKS_EPOSTA, sifre_hash=hash_password("x1234567"), rol=Rol.OGRENCI, ad="Biri"))
    with pytest.raises(RuntimeError, match="başka bir rolde"):
        ensure_sks_account(repo, ayarlar(sks_email=SKS_EPOSTA, sks_password=SKS_PAROLA))


def test_sks_hesabi_giris_yapar_ve_sks_ucuna_erisir(client, repo):
    ensure_sks_account(repo, ayarlar(sks_email=SKS_EPOSTA, sks_password=SKS_PAROLA))
    r = client.post("/api/v1/auth/login", json={"eposta": SKS_EPOSTA, "sifre": SKS_PAROLA})
    assert r.status_code == 200
    assert r.json()["kullanici"]["rol"] == "sks"
