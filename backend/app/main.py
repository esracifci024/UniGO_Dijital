from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.core.errors import register_exception_handlers
from app.core.seed import ensure_sks_account, seed_demo_data
from app.repositories.events import get_event_repository
from app.repositories.users import get_user_repository


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    ensure_sks_account(get_user_repository(), settings)
    if settings.demo_verisi:
        seed_demo_data(get_user_repository(), get_event_repository())
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version=settings.app_version, lifespan=lifespan)
    register_exception_handlers(app)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router, prefix=settings.api_prefix)
    return app


app = create_app()
