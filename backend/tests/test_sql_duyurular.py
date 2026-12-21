"""Supabase'deki deu_duyurulari tablosunu okuyan deponun testleri.

Bu testler yalnızca okur, veritabanında hiçbir şeyi değiştirmez. DATABASE_URL boşsa
"atlandı" (skipped) olarak geçer.
"""

import pytest

from app.core.config import get_settings
from app.models.duyuru import DuyuruKategorisi
from app.repositories.duyurular import DuyuruFiltresi

if not get_settings().database_url:
    pytest.skip("DATABASE_URL boş; Supabase duyuru testleri atlandı.", allow_module_level=True)

from app.repositories.sql_duyurular import get_sql_duyuru_repository  # noqa: E402


@pytest.fixture(scope="module")
def depo():
    return get_sql_duyuru_repository()


def test_tablo_okunur_ve_tarih_sirasiyla_gelir(depo):
    duyurular = depo.list(DuyuruFiltresi())
    assert duyurular, "deu_duyurulari tablosu boş"
    tarihler = [d.baslangic_tarihi for d in duyurular]
    assert tarihler == sorted(tarihler)


def test_one_cikan_filtresi(depo):
    one_cikanlar = depo.list(DuyuruFiltresi(one_cikan=True))
    assert one_cikanlar
    assert all(d.one_cikan for d in one_cikanlar)


def test_kategori_filtresi(depo):
    for kategori in DuyuruKategorisi:
        assert all(d.kategori == kategori for d in depo.list(DuyuruFiltresi(kategori=kategori)))


def test_tarih_filtresi(depo):
    hepsi = depo.list(DuyuruFiltresi())
    sinir = hepsi[len(hepsi) // 2].baslangic_tarihi
    for d in depo.list(DuyuruFiltresi(tarihten_itibaren=sinir)):
        assert (d.bitis_tarihi or d.baslangic_tarihi) >= sinir
