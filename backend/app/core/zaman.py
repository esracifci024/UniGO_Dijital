"""Saat dilimi ve metin yardımcıları.

Türkiye 2016'dan beri yıl boyu UTC+3 kullanır; bu yüzden ek paket (tzdata) gerektirmeyen
sabit bir saat dilimi yeterlidir. Saat dilimi belirtilmeden gelen tarihler Türkiye saati sayılır.
"""

from datetime import datetime, timedelta, timezone

TR = timezone(timedelta(hours=3), "TRT")


def simdi() -> datetime:
    """Şu anki Türkiye saati. Testlerde bağımlılık olarak değiştirilebilir."""
    return datetime.now(TR)


def tr_saati(dt: datetime) -> datetime:
    return dt.replace(tzinfo=TR) if dt.tzinfo is None else dt.astimezone(TR)


def tr_kucuk(metin: str) -> str:
    """Türkçe büyük/küçük harf farkını gözetmeden aramak için: 'İzmir' -> 'izmir', 'IŞIK' -> 'ışık'."""
    return metin.replace("I", "ı").replace("İ", "i").lower()
