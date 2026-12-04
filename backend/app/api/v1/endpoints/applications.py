from fastapi import APIRouter, HTTPException, Query

from app.repositories.application_repository import application_repository
from app.schemas.application import LoanApplication, LoanApplicationList

router = APIRouter()


@router.get("", response_model=LoanApplicationList)
async def get_applications(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    applications = application_repository.get_all(
        limit=limit,
        offset=offset,
    )

    return LoanApplicationList(
        items=applications,
        total=application_repository.get_total_count(),
    )


@router.get("/{application_id}", response_model=LoanApplication)
async def get_application(application_id: str):
    application = application_repository.get_by_id(application_id)

    if application is None:
        raise HTTPException(
            status_code=404,
            detail=f"Application '{application_id}' not found",
        )

    return application
