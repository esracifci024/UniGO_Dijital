"""Sunucu açılırken çalışan başlangıç verisi: önceden tanımlı SKS hesabı.

SKS hesabı kayıt ekranından açılamaz. E-posta ve parola backend/.env içindeki
SKS_EMAIL ve SKS_PASSWORD değerlerinden okunur. Hesap zaten varsa dokunulmaz.
Bu işlem kullanıcı deposu üzerinden yapıldığı için UNI-37 ile Supabase'e geçildiğinde
de aynı şekilde çalışır.
"""

import logging
import secrets
from datetime import datetime, timedelta

from app.core.config import Settings
from app.core.security import hash_password
from app.core.zaman import simdi
from app.models.event import Event, Kategori
from app.models.user import OnayDurumu, Rol, User
from app.repositories.events import EtkinlikFiltresi, EventRepository
from app.repositories.users import UserRepository
from app.schemas.auth import SIFRE_KURALI, sifre_gecerli_mi

logger = logging.getLogger("unigo.seed")


def ensure_sks_account(repo: UserRepository, settings: Settings) -> User | None:
    email = (settings.sks_email or "").strip().lower()
    password = settings.sks_password or ""
    if not email:
        logger.warning("SKS_EMAIL tanımlı değil; SKS hesabı oluşturulmadı.")
        return None
    if not password:
        logger.warning("SKS_PASSWORD tanımlı değil; SKS hesabı (%s) oluşturulmadı.", email)
        return None
    if not sifre_gecerli_mi(password):
        raise RuntimeError(f"SKS_PASSWORD geçersiz. {SIFRE_KURALI}")

    existing = repo.get_by_email(email)
    if existing is not None:
        if existing.rol != Rol.SKS:
            raise RuntimeError(f"SKS_EMAIL ({email}) başka bir rolde kayıtlı bir hesaba ait.")
        return existing

    user = repo.add(User(eposta=email, sifre_hash=hash_password(password), rol=Rol.SKS, ad=settings.sks_name))
    logger.info("SKS hesabı oluşturuldu: %s", email)
    return user


# (topluluk adı, e-posta öneki, açıklama)
_DEMO_TOPLULUKLAR = [
    ("Yönetim Bilişim Kulübü", "ybk", "Yazılım, veri ve iş dünyası üzerine etkinlikler."),
    ("Müzik Topluluğu", "muzik", "Konserler ve müzik atölyeleri."),
    ("Siber Güvenlik Topluluğu", "siber", "CTF yarışmaları ve güvenlik atölyeleri."),
    ("Girişimcilik Topluluğu", "girisim", "Girişimcilerle buluşmalar ve seminerler."),
    ("Fotoğrafçılık Kulübü", "foto", "Fotoğraf yürüyüşleri ve sergiler."),
    ("Tiyatro Topluluğu", "tiyatro", "Oyunlar ve doğaçlama atölyeleri."),
]

# (başlık, kategori, bugünden gün farkı, saat, konum, enlem, boylam, topluluk sırası, onay durumu)
_DEMO_ETKINLIKLER = [
    ("Yapay Zeka ve Kariyer Zirvesi", Kategori.KONFERANS, 3, 14, "Tınaztepe Kampüsü, Kültür Merkezi", 38.371, 27.203, 0, OnayDurumu.ONAYLANDI),
    ("Kış Konseri", Kategori.KONSER, 5, 19, "Tınaztepe Kampüsü, Açık Hava Sahnesi", 38.372, 27.204, 1, OnayDurumu.ONAYLANDI),
    ("Siber Güvenlik Atölyesi", Kategori.ATOLYE, 0, None, "Dokuzçeşmeler Kampüsü, Laboratuvar 2", 38.3853, 27.1812, 2, OnayDurumu.ONAYLANDI),
    ("Girişimcilik Semineri", Kategori.SEMINER, 8, 13, "Dokuzçeşmeler Kampüsü, Konferans Salonu", 38.3850, 27.1815, 3, OnayDurumu.ONAYLANDI),
    ("Fotoğraf Yürüyüşü", Kategori.ETKINLIK, -6, 11, "Alsancak", 38.434, 27.142, 4, OnayDurumu.ONAYLANDI),
    ("Tiyatro Gecesi", Kategori.ETKINLIK, 11, 20, "Tınaztepe Kampüsü, Tiyatro Salonu", 38.371, 27.202, 5, OnayDurumu.ONAYLANDI),
    ("Bahar Şenliği Hazırlık Toplantısı", Kategori.ETKINLIK, 14, 15, "Tınaztepe Kampüsü, Öğrenci Merkezi", 38.370, 27.205, 1, OnayDurumu.ONAYLANDI),
]

# Katılım ayarları örnekleri: (başlık -> alanlar). Form bağlantıları örnek adreslerdir.
_DEMO_KATILIM = {
    "Yapay Zeka ve Kariyer Zirvesi": {"katilim_formu_url": "https://forms.example.com/yapay-zeka-zirvesi"},
    "Siber Güvenlik Atölyesi": {"katilim_formu_url": "https://forms.example.com/siber-atolye", "katilim_onayi_gerekli": True},
    "Tiyatro Gecesi": {"katilim_formu_url": "https://forms.example.com/tiyatro-gecesi", "basvuru_acik": False},
}


def seed_demo_data(users: UserRepository, events: EventRepository, an: datetime | None = None) -> int:
    """Örnek toplulukları ve etkinlikleri ekler; daha önce eklenmişse bir şey yapmaz.

    Demo toplulukların parolası rastgeledir, bu hesaplarla giriş yapılamaz. Tarihler bugüne göre
    hesaplanır; böylece her gün yaklaşan, devam eden ve tamamlanmış etkinlikler bulunur.
    "Siber Güvenlik Atölyesi" her zaman şu anda devam ediyor görünür.
    """
    an = an or simdi()
    topluluklar = []
    for ad, onek, aciklama in _DEMO_TOPLULUKLAR:
        eposta = f"{onek}@demo.unigo.local"
        mevcut = users.get_by_email(eposta)
        if mevcut is None:
            mevcut = users.add(User(
                eposta=eposta,
                sifre_hash=hash_password(secrets.token_urlsafe(24)),
                rol=Rol.TOPLULUK,
                ad=ad,
                aciklama=aciklama,
            ))
        topluluklar.append(mevcut)

    if events.list(EtkinlikFiltresi(topluluk_id=topluluklar[0].id)):
        return 0

    bugun = an.replace(minute=0, second=0, microsecond=0)
    for baslik, kategori, gun, saat, konum, enlem, boylam, sira, onay in _DEMO_ETKINLIKLER:
        baslangic = bugun - timedelta(hours=1) if saat is None else (bugun + timedelta(days=gun)).replace(hour=saat)
        events.add(Event(
            baslik=baslik, kategori=kategori, baslangic=baslangic, konum_adi=konum,
            enlem=enlem, boylam=boylam, topluluk_id=topluluklar[sira].id, onay_durumu=onay,
            **_DEMO_KATILIM.get(baslik, {}),
        ))
    logger.info("Demo verisi eklendi: %d topluluk, %d etkinlik.", len(topluluklar), len(_DEMO_ETKINLIKLER))
    return len(_DEMO_ETKINLIKLER)
