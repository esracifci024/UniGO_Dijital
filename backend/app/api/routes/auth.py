"""Kayıt, giriş, oturumdaki kullanıcı ve çıkış uç noktaları (UNI-23)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Response, status

from app.api.deps import get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.models.belge import Belge, dosya_adi_temizle, icerik_turu_bul
from app.models.user import OnayDurumu, Rol, User
from app.repositories.belgeler import BelgeRepository, get_belge_repository
from app.repositories.users import UserRepository, get_user_repository
from app.schemas.auth import GirisIstegi, KullaniciYaniti, OgrenciKayit, TokenYaniti, ToplulukKayit

router = APIRouter(prefix="/auth", tags=["auth"])

_HATALI_GIRIS = "E-posta ya da parola hatalı."


def _kaydet(repo: UserRepository, user: User) -> User:
    try:
        return repo.add(user)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))


@router.post("/register/student", response_model=KullaniciYaniti, status_code=status.HTTP_201_CREATED)
def register_student(body: OgrenciKayit, repo: UserRepository = Depends(get_user_repository)):
    """Öğrenci hesabı oluşturur. Hesap hemen kullanılabilir."""
    user = _kaydet(repo, User(
        eposta=body.eposta,
        sifre_hash=hash_password(body.sifre),
        rol=Rol.OGRENCI,
        ad=body.ad_soyad.strip(),
        bolum=body.bolum,
        sinif=body.sinif,
        ilgi_alanlari=body.ilgi_alanlari,
    ))
    return KullaniciYaniti.from_user(user)


@router.post("/register/community", response_model=KullaniciYaniti, status_code=status.HTTP_201_CREATED)
def register_community(
    body: Annotated[ToplulukKayit, Form()],
    repo: UserRepository = Depends(get_user_repository),
    belgeler: BelgeRepository = Depends(get_belge_repository),
):
    """Topluluk hesabı oluşturur. SKS, yüklenen belgeyi inceleyip onaylayana kadar hesapla giriş yapılamaz."""
    icerik = body.belge.file.read()
    user = _kaydet(repo, User(
        eposta=body.eposta,
        sifre_hash=hash_password(body.sifre),
        rol=Rol.TOPLULUK,
        ad=body.topluluk_adi.strip(),
        onay_durumu=OnayDurumu.BEKLIYOR,
    ))
    try:
        belgeler.ekle(user.id, Belge(dosya_adi_temizle(body.belge.filename), icerik_turu_bul(icerik), icerik))
    except Exception:
        repo.delete(user.id)  # belgesiz başvuru kalmasın; topluluk aynı e-postayla yeniden deneyebilsin
        raise
    return KullaniciYaniti.from_user(user)


@router.post("/login", response_model=TokenYaniti)
def login(body: GirisIstegi, repo: UserRepository = Depends(get_user_repository)):
    user = repo.get_by_email(body.eposta)
    if not verify_password(body.sifre, user.sifre_hash if user else None):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=_HATALI_GIRIS)
    if user.onay_durumu == OnayDurumu.BEKLIYOR:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Topluluk hesabınız SKS onayı bekliyor.")
    if user.onay_durumu == OnayDurumu.REDDEDILDI:
        detay = "Topluluk hesabınız SKS tarafından onaylanmadı."
        if user.red_aciklamasi:
            detay += f" Açıklama: {user.red_aciklamasi}"
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detay)
    return TokenYaniti(
        access_token=create_access_token(user.id, user.rol.value),
        kullanici=KullaniciYaniti.from_user(user),
    )


@router.get("/me", response_model=KullaniciYaniti)
def me(user: User = Depends(get_current_user)):
    return KullaniciYaniti.from_user(user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(_: User = Depends(get_current_user)):
    """Belirteçler sunucuda saklanmadığı için çıkış, ön yüzün belirteci silmesiyle tamamlanır.
    Bu uç nokta belirtecin hâlâ geçerli olduğunu doğrular ve 204 döner."""
    return Response(status_code=status.HTTP_204_NO_CONTENT)
