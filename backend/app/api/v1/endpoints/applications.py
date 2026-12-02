from fastapi import APIRouter, HTTPException, Query

from app.repositories.dashboard_repository import dashboard_repository
from app.schemas.application import LoanApplication, LoanApplicationList

router = APIRouter()


@router.get("", response_model=LoanApplicationList)
async def get_applications(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    applications = dashboard_repository.get_recent_applications()

    return LoanApplicationList(
        items=applications[offset:offset + limit],
        total=len(applications),
    )


@router.get("/{application_id}", response_model=LoanApplication)
async def get_application(application_id: str):
    applications = dashboard_repository.get_recent_applications()

    for application in applications:
        if application.id == application_id:
            return application

    raise HTTPException(
        status_code=404,
        detail=f"Application '{application_id}' not found",
    )
