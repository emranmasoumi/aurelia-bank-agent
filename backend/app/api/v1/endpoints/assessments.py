import logging

from fastapi import APIRouter, HTTPException

from app.agents.loan_assessment.graph import loan_assessment_graph
from app.schemas.assessment import (
    LoanAssessmentRequest,
    LoanAssessmentResponse,
)

router = APIRouter()

logger = logging.getLogger(__name__)


@router.post(
    "/run",
    response_model=LoanAssessmentResponse,
    summary="Run preliminary loan assessment",
    description=(
        "Runs the loan assessment workflow, including financial analysis, "
        "policy retrieval, and report generation. "
        "A human reviewer must make the final lending decision."
    ),
)
def run_loan_assessment(
    request: LoanAssessmentRequest,
) -> LoanAssessmentResponse:
    """
    Execute the LangGraph loan assessment workflow.
    """

    try:
        # Convert validated Pydantic input into LangGraph state.
        initial_state = {
            "application": {
                "id": request.application.id,
                "applicant": request.application.applicant,
                "loan_type": request.application.loan_type,
                "requested_amount": request.application.requested_amount,
            },
            "financial_data": {
                "monthly_income": request.financial_data.monthly_income,
                "monthly_expenses": request.financial_data.monthly_expenses,
                "existing_monthly_debt": (
                    request.financial_data.existing_monthly_debt
                ),
                "annual_interest_rate": (
                    request.financial_data.annual_interest_rate
                ),
                "loan_term_months": (
                    request.financial_data.loan_term_months
                ),
            },
            "documents_received": request.documents_received,
        }

        # Execute the complete LangGraph workflow.
        result = loan_assessment_graph.invoke(initial_state)

        assessment = result.get("assessment", {})

        return LoanAssessmentResponse(
            assessment=assessment,
            report=result.get("report", ""),
            report_source=result.get("report_source", "unknown"),
            report_error=result.get("report_error", ""),
            monthly_payment=result.get("monthly_payment"),
            dti_ratio=result.get("dti_ratio"),
            missing_documents=result.get("missing_documents", []),
            policy_retrieval_status=result.get(
                "policy_retrieval_status", "not_run"
            ),
            policy_retrieval_error=result.get(
                "policy_retrieval_error", ""
            ),
            policy_sources=result.get("policy_sources", []),
            errors=result.get("errors", []),
        )

    except Exception:
        logger.exception("Loan assessment execution failed.")

        raise HTTPException(
            status_code=500,
            detail="The loan assessment could not be completed.",
        )
