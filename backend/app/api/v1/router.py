from fastapi import APIRouter

from app.api.v1.endpoints import (
    applications,
    assessments,
    dashboard,
)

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

api_router.include_router(
    assessments.router,
    prefix="/assessments",
    tags=["Loan Assessments"],
)
