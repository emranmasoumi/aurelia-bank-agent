from fastapi import APIRouter

from app.api.v1.endpoints import applications, dashboard

api_router = APIRouter()

api_router.include_router(
    dashboard.router,
    prefix="/dashboard",
    tags=["Dashboard"],
)

api_router.include_router(
    applications.router,
    prefix="/applications",
    tags=["Applications"],
)
