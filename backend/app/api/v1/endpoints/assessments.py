import logging

from fastapi import APIRouter, HTTPException

from app.agents.loan_assessment.graph import loan_assessment_graph
from app.repositories.application_data_repository import (
    application_data_repository,
)
from app.repositories.assessment_repository import assessment_repository
from app.schemas.assessment import (
    AssessmentDetailResponse,
    AssessmentReviewRequest,
    AssessmentReviewResponse,
    AssessmentRunResponse,
)

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post(
    "/applications/{application_id}/run",
    response_model=AssessmentRunResponse,
    summary="Run an AI-assisted loan assessment",
)
def run_application_assessment(application_id: str):
    data = application_data_repository.get_assessment_data(application_id)

    if data is None:
        raise HTTPException(
            status_code=404,
            detail="Application or linked bank account was not found.",
        )

    try:
        result = loan_assessment_graph.invoke(data)

        if result.get("errors"):
            raise HTTPException(
                status_code=422,
                detail={
                    "message": "Assessment input validation failed.",
                    "errors": result["errors"],
                },
            )

        saved = assessment_repository.create_assessment(
            application_id,
            result,
        )

        return AssessmentRunResponse(**saved)

    except HTTPException:
        raise
    except Exception:
        logger.exception(
            "Assessment execution failed for application %s",
            application_id,
        )
        raise HTTPException(
            status_code=500,
            detail="The loan assessment could not be completed.",
        )


@router.get(
    "/applications/{application_id}/latest",
    response_model=AssessmentDetailResponse,
    summary="Get the latest assessment for an application",
)
def get_latest_assessment(application_id: str):
    result = assessment_repository.get_latest(application_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="No assessment has been generated for this application.",
        )

    return AssessmentDetailResponse(**result)


@router.post(
    "/{assessment_id}/review",
    response_model=AssessmentReviewResponse,
    summary="Record a human review",
)
def create_assessment_review(
    assessment_id: str,
    request: AssessmentReviewRequest,
):
    result = assessment_repository.create_review(
        assessment_id=assessment_id,
        reviewer_name=request.reviewer_name,
        decision=request.decision,
        comments=request.comments,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Assessment was not found.",
        )

    return AssessmentReviewResponse(**result)
