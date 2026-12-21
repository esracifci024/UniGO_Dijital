"""Doğrulama hatalarını Türkçe ve ön yüzün doğrudan gösterebileceği biçimde döndürür.

Tüm hata yanıtları aynı şekildedir:
    {"detail": "Ekranda gösterilecek ilk mesaj", "hatalar": [{"alan": "eposta", "mesaj": "..."}]}
401/403 gibi diğer hatalarda yalnızca "detail" bulunur; ön yüz her durumda "detail"i gösterebilir.
FastAPI'nin kendi İngilizce mesajları (bozuk gövde, bilinmeyen adres, yanlış yöntem) da Türkçeye çevrilir.
"""

from fastapi import FastAPI, Request, status
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

# FastAPI/Starlette'in kendi ürettiği İngilizce hata mesajlarının Türkçesi.
# Uç noktalarımızın verdiği mesajlar zaten Türkçe olduğu için bu sözlükte yoktur ve olduğu gibi döner.
CEVIRILER = {
    "There was an error parsing the body": "İstek gövdesi okunamadı. Metnin UTF-8 olarak gönderildiğinden emin olun.",
    "Not Found": "İstenen adres bulunamadı.",
    "Method Not Allowed": "Bu adres bu istek yöntemiyle kullanılamaz.",
    "Not authenticated": "Oturum açmanız gerekiyor.",
}

ALAN_ADLARI = {
    "eposta": "E-posta",
    "sifre": "Parola",
    "ad_soyad": "Ad soyad",
    "topluluk_adi": "Topluluk adı",
    "bolum": "Bölüm",
    "sinif": "Sınıf",
    "ilgi_alanlari": "İlgi alanları",
    "aciklama": "Açıklama",
    "belge": "Topluluk belgesi",
    "gorsel": "Fotoğraf",
    "ad": "Ad",
    "baslik": "Başlık",
    "kategori": "Kategori",
    "baslangic": "Başlangıç",
    "bitis": "Bitiş",
    "konum_adi": "Konum",
    "konum": "Konum",
    "enlem": "Enlem",
    "boylam": "Boylam",
    "tarih": "Tarih",
    "durum": "Durum",
    "onay_durumu": "Onay durumu",
    "topluluk_id": "Topluluk numarası",
    "event_id": "Etkinlik numarası",
    "community_id": "Topluluk numarası",
    "q": "Arama",
    "katilim_formu_url": "Katılım formu bağlantısı",
    "katilim_onayi_gerekli": "Katılım onayı",
    "basvuru_acik": "Başvuru durumu",
    "basvuru_url": "Başvuru bağlantısı",
    "logo_url": "Logo adresi",
}


def _alan(loc: tuple) -> str | None:
    # loc örnekleri: ("body", "eposta"), ("body", "ilgi_alanlari", 0), ("body",)
    parcalar = [p for p in loc[1:] if isinstance(p, str)]
    return parcalar[0] if parcalar else None


def _sayi(deger) -> str:
    return str(int(deger)) if isinstance(deger, float) and deger.is_integer() else str(deger)


def turkce_mesaj(hata: dict) -> str:
    tur = hata.get("type", "")
    ctx = hata.get("ctx") or {}
    alan = _alan(tuple(hata.get("loc", ())))
    ad = ALAN_ADLARI.get(alan, alan or "Alan")

    if tur == "json_invalid":
        return "İstek gövdesi geçerli bir JSON değil."
    if alan is None and tur in ("missing", "model_attributes_type", "dict_type"):
        return "İstek gövdesi eksik ya da hatalı."
    if tur == "missing":
        return f"{ad} alanı zorunludur."
    if tur == "string_too_short":
        if ctx.get("min_length", 0) <= 1:
            return f"{ad} boş bırakılamaz."
        return f"{ad} en az {ctx['min_length']} karakter olmalı."
    if tur == "string_too_long":
        return f"{ad} en fazla {ctx.get('max_length')} karakter olabilir."
    if tur == "too_long":
        return f"{ad} en fazla {ctx.get('max_length')} öğe içerebilir."
    if tur == "greater_than_equal":
        return f"{ad} en az {_sayi(ctx.get('ge'))} olmalı."
    if tur == "less_than_equal":
        return f"{ad} en fazla {_sayi(ctx.get('le'))} olmalı."
    if tur in ("int_parsing", "int_type", "int_from_float"):
        return f"{ad} tam sayı olmalı."
    if tur in ("float_parsing", "float_type"):
        return f"{ad} sayı olmalı."
    if tur == "enum":
        secenekler = str(ctx.get("expected", "")).replace("'", "").replace(" or ", ", ")
        return f"{ad} şunlardan biri olmalı: {secenekler}."
    if tur.startswith("datetime_"):
        return f"{ad} geçerli bir tarih ve saat olmalı (ör. 2026-12-10T14:00)."
    if tur.startswith("date_"):
        return f"{ad} geçerli bir tarih olmalı (ör. 2026-12-10)."
    if tur in ("bool_parsing", "bool_type"):
        return f"{ad} true ya da false olmalı."
    if tur == "string_type":
        return f"{ad} metin olmalı."
    if tur == "list_type":
        return f"{ad} bir liste olmalı."
    if tur == "value_error":
        # EmailStr'in kendi hatası İngilizcedir; bizim ValueError mesajlarımız zaten Türkçe.
        if alan == "eposta" and "email" in str(hata.get("msg", "")).lower():
            return "Geçerli bir e-posta adresi girin."
        hata_nesnesi = ctx.get("error")
        return str(hata_nesnesi) if hata_nesnesi else f"{ad} geçersiz."
    return f"{ad} geçersiz."


async def _dogrulama_hatasi(_: Request, exc: RequestValidationError) -> JSONResponse:
    hatalar = [{"alan": _alan(tuple(h.get("loc", ()))), "mesaj": turkce_mesaj(h)} for h in exc.errors()]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": hatalar[0]["mesaj"] if hatalar else "İstek geçersiz.", "hatalar": hatalar},
    )


async def _http_hatasi(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    if isinstance(exc.detail, str) and exc.detail in CEVIRILER:
        exc = StarletteHTTPException(exc.status_code, CEVIRILER[exc.detail], headers=exc.headers)
    return await http_exception_handler(request, exc)


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(RequestValidationError, _dogrulama_hatasi)
    app.add_exception_handler(StarletteHTTPException, _http_hatasi)
