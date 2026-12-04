from typing import Any, TypedDict


class LoanAssessmentState(TypedDict, total=False):
    application: dict[str, Any]
    financial_data: dict[str, Any]

    documents_received: list[str]
    required_documents: list[str]
    missing_documents: list[str]

    monthly_payment: float
    dti_ratio: float

    policy_context: list[str]
    policy_sources: list[dict[str, Any]]
    policy_retrieval_status: str
    policy_retrieval_error: str

    assessment: dict[str, Any]
    report: str
    report_source: str
    report_error: str
    errors: list[str]
