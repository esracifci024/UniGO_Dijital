"""DEÜ duyuruları uç noktası.

Herkese açıktır (giriş gerekmez). Ana sayfanın üst menüsü `?one_cikan=true` ile yalnızca
öne çıkan duyuruları çeker.
"""

from datetime import date

from fastapi import APIRouter, Depends, Query

from app.models.duyuru import DuyuruKategorisi
from app.repositories.duyurular import DuyuruFiltresi, DuyuruRepository, get_duyuru_repository
from app.schemas.duyuru import DuyuruYaniti

router = APIRouter(prefix="/duyurular", tags=["duyurular"])


@router.get("", response_model=list[DuyuruYaniti])
def list_duyurular(
    kategori: DuyuruKategorisi | None = None,
    one_cikan: bool | None = Query(default=None, description="true: yalnızca üst menüde gösterilecekler"),
    tarih: date | None = Query(default=None, description="Bu tarihte ya da sonrasında süren duyurular (YYYY-AA-GG)"),
    repo: DuyuruRepository = Depends(get_duyuru_repository),
):
    """DEÜ duyurularını başlangıç tarihine göre listeler."""
    filtre = DuyuruFiltresi(kategori=kategori, one_cikan=one_cikan, tarihten_itibaren=tarih)
    return [DuyuruYaniti.from_duyuru(d) for d in repo.list(filtre)]
