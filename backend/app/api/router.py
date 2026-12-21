"""Tüm API router'larının toplandığı ana router.

Yeni modüller (auth, events, communities, sks) buraya eklenir:
    api_router.include_router(events.router, prefix="/events")
"""

from fastapi import APIRouter

from app.api.routes import auth, communities, duyurular, events, health, sks, students

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(events.router)
api_router.include_router(communities.router)
api_router.include_router(sks.router)
api_router.include_router(duyurular.router)
api_router.include_router(students.router)
