"""Supabase'deki deu_duyurulari tablosunu okuyan depo."""

from __future__ import annotations

from functools import lru_cache

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, sessionmaker

from app.db.baglanti import get_read_session_factory
from app.db.tablolar import DuyuruSatiri
from app.models.duyuru import Duyuru, DuyuruKategorisi
from app.repositories.duyurular import DuyuruFiltresi


def _duyuruya_cevir(s: DuyuruSatiri) -> Duyuru:
    return Duyuru(
        id=s.id,
        baslik=s.baslik,
        kategori=DuyuruKategorisi(s.kategori),
        aciklama=s.aciklama,
        baslangic_tarihi=s.baslangic_tarihi,
        bitis_tarihi=s.bitis_tarihi,
        yer=s.yer,
        duzenleyen=s.duzenleyen,
        kaynak_link=s.kaynak_link,
        one_cikan=s.one_cikan,
    )


class SqlDuyuruRepository:
    def __init__(self, oturum_fabrikasi: sessionmaker[Session]) -> None:
        self._oturum = oturum_fabrikasi

    def list(self, filtre: DuyuruFiltresi) -> list[Duyuru]:
        sorgu = select(DuyuruSatiri).order_by(DuyuruSatiri.baslangic_tarihi, DuyuruSatiri.id)
        if filtre.kategori:
            sorgu = sorgu.where(DuyuruSatiri.kategori == DuyuruKategorisi(filtre.kategori).value)
        if filtre.one_cikan is not None:
            sorgu = sorgu.where(DuyuruSatiri.one_cikan == filtre.one_cikan)
        if filtre.tarihten_itibaren:
            sorgu = sorgu.where(
                or_(
                    DuyuruSatiri.bitis_tarihi >= filtre.tarihten_itibaren,
                    (DuyuruSatiri.bitis_tarihi.is_(None)) & (DuyuruSatiri.baslangic_tarihi >= filtre.tarihten_itibaren),
                )
            )
        with self._oturum() as s:
            return [_duyuruya_cevir(satir) for satir in s.scalars(sorgu)]


@lru_cache
def get_sql_duyuru_repository() -> SqlDuyuruRepository | None:
    fabrika = get_read_session_factory()
    return SqlDuyuruRepository(fabrika) if fabrika else None
