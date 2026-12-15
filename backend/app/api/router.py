from fastapi import APIRouter

from app.api.routes import dashboard, trips

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(trips.router, prefix="/trips", tags=["trips"])
