"""Uç noktalarda kullanılan ortak bağımlılıklar: oturumdaki kullanıcı ve rol kontrolü.

Kullanım:
    @router.get("/sks/ozet")
    def ozet(user: User = Depends(require_roles(Rol.SKS))): ...
"""

from collections.abc import Callable

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security import decode_access_token
from app.models.user import Rol, User
from app.repositories.users import UserRepository, get_user_repository

_bearer = HTTPBearer(auto_error=False, description="Giriş yanıtındaki access_token")


def _yetkisiz(detay: str = "Oturum açmanız gerekiyor.") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detay,
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    repo: UserRepository = Depends(get_user_repository),
) -> User:
    if credentials is None:
        raise _yetkisiz()
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise _yetkisiz("Oturumunuz geçersiz ya da süresi dolmuş. Lütfen tekrar giriş yapın.")
    user = repo.get_by_id(user_id)
    if user is None:
        raise _yetkisiz("Oturumunuz geçersiz ya da süresi dolmuş. Lütfen tekrar giriş yapın.")
    return user


def get_optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    repo: UserRepository = Depends(get_user_repository),
) -> User | None:
    """Herkese açık uç noktalar için: belirteç yoksa None, varsa ve geçersizse 401."""
    if credentials is None:
        return None
    return get_current_user(credentials, repo)


def require_roles(*roller: Rol) -> Callable[..., User]:
    """Yalnızca verilen rollerdeki kullanıcıların erişebildiği bir bağımlılık döndürür."""

    def _kontrol(user: User = Depends(get_current_user)) -> User:
        if user.rol not in roller:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bu işlem için yetkiniz yok.")
        return user

    return _kontrol
