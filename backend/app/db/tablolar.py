"""Supabase'deki kullanicilar ve etkinlikler tablolarının SQLAlchemy tanımları (UNI-37).

Uygulamanın geri kalanı bu sınıfları görmez; depolar satırları app.models içindeki
User ve Event dataclass'larına çevirir.
"""

from datetime import date, datetime

from sqlalchemy import BigInteger, Boolean, Date, DateTime, Double, ForeignKey, Identity, LargeBinary, SmallInteger, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class KullaniciSatiri(Base):
    __tablename__ = "kullanicilar"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    eposta: Mapped[str] = mapped_column(Text, unique=True)
    sifre_hash: Mapped[str] = mapped_column(Text)
    rol: Mapped[str] = mapped_column(Text)
    ad: Mapped[str] = mapped_column(Text)
    onay_durumu: Mapped[str] = mapped_column(Text)
    bolum: Mapped[str | None] = mapped_column(Text)
    sinif: Mapped[int | None] = mapped_column(SmallInteger)
    ilgi_alanlari: Mapped[list[str]] = mapped_column(ARRAY(Text))
    aciklama: Mapped[str | None] = mapped_column(Text)
    red_aciklamasi: Mapped[str | None] = mapped_column(Text)
    basvuru_url: Mapped[str | None] = mapped_column(Text)
    logo_url: Mapped[str | None] = mapped_column(Text)  # Topluluk logosunun adresi, boş olabilir
    olusturma: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class EtkinlikSatiri(Base):
    __tablename__ = "etkinlikler"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    topluluk_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("kullanicilar.id", ondelete="CASCADE"))
    baslik: Mapped[str] = mapped_column(Text)
    kategori: Mapped[str] = mapped_column(Text)
    aciklama: Mapped[str | None] = mapped_column(Text)
    baslangic: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    bitis: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    konum_adi: Mapped[str] = mapped_column(Text)
    enlem: Mapped[float | None] = mapped_column(Double)
    boylam: Mapped[float | None] = mapped_column(Double)
    katilim_formu_url: Mapped[str | None] = mapped_column(Text)
    gorsel_url: Mapped[str | None] = mapped_column(Text)  # UNI-69: Storage'daki fotoğrafın adresi, boş olabilir
    katilim_onayi_gerekli: Mapped[bool] = mapped_column(Boolean)
    basvuru_acik: Mapped[bool] = mapped_column(Boolean)
    onay_durumu: Mapped[str] = mapped_column(Text)
    red_aciklamasi: Mapped[str | None] = mapped_column(Text)
    olusturma: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class BelgeSatiri(Base):
    """Topluluğun başvuru belgesi (UNI-59). Her topluluğun tek belgesi vardır."""

    __tablename__ = "topluluk_belgeleri"

    topluluk_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("kullanicilar.id", ondelete="CASCADE"), primary_key=True, autoincrement=False)
    dosya_adi: Mapped[str] = mapped_column(Text)
    icerik_turu: Mapped[str] = mapped_column(Text)
    icerik: Mapped[bytes] = mapped_column(LargeBinary)
    yukleme_tarihi: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class TakvimSatiri(Base):
    """Öğrencinin takvimine kaydettiği etkinlik (UNI-58)."""

    __tablename__ = "takvim_kayitlari"
    __table_args__ = (UniqueConstraint("kullanici_id", "etkinlik_id", name="takvim_kayitlari_tekil"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    kullanici_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("kullanicilar.id", ondelete="CASCADE"))
    etkinlik_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("etkinlikler.id", ondelete="CASCADE"))
    kayit_tarihi: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class DuyuruSatiri(Base):
    """DEÜ'nün resmi etkinlik duyuruları; üst menüde one_cikan=True olanlar gösterilir."""

    __tablename__ = "deu_duyurulari"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    baslik: Mapped[str] = mapped_column(Text)
    kategori: Mapped[str] = mapped_column(Text)
    aciklama: Mapped[str | None] = mapped_column(Text)
    baslangic_tarihi: Mapped[date] = mapped_column(Date)
    bitis_tarihi: Mapped[date | None] = mapped_column(Date)
    yer: Mapped[str | None] = mapped_column(Text)
    duzenleyen: Mapped[str | None] = mapped_column(Text)
    kaynak_link: Mapped[str | None] = mapped_column(Text)
    one_cikan: Mapped[bool] = mapped_column(Boolean)
    olusturulma_zamani: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
