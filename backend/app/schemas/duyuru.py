"""DEÜ duyurusu yanıt şeması."""

from datetime import date

from pydantic import BaseModel, Field

from app.models.duyuru import Duyuru, DuyuruKategorisi


class DuyuruYaniti(BaseModel):
    id: int
    baslik: str
    kategori: DuyuruKategorisi
    aciklama: str | None
    baslangic_tarihi: date
    bitis_tarihi: date | None
    yer: str | None
    duzenleyen: str | None
    kaynak_link: str | None = Field(description="Duyurunun kaynağı olan haber ya da sayfa")
    one_cikan: bool = Field(description="True ise üst menüde gösterilir")

    @classmethod
    def from_duyuru(cls, d: Duyuru) -> "DuyuruYaniti":
        return cls(
            id=d.id,
            baslik=d.baslik,
            kategori=d.kategori,
            aciklama=d.aciklama,
            baslangic_tarihi=d.baslangic_tarihi,
            bitis_tarihi=d.bitis_tarihi,
            yer=d.yer,
            duzenleyen=d.duzenleyen,
            kaynak_link=d.kaynak_link,
            one_cikan=d.one_cikan,
        )
