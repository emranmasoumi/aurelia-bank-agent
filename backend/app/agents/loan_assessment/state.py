from typing import Any, TypedDict


class LoanAssessmentState(TypedDict, total=False):
    application: dict[str, Any]
    financial_data: dict[str, Any]
    customer_profile: dict[str, Any]
    account: dict[str, Any]
    transactions: list[dict[str, Any]]

    monthly_payment: float
    dti_ratio: float
    financial_metrics: dict[str, Any]
    risk_level: str
    findings: list[str]
    errors: list[str]

    policy_context: list[str]
    policy_sources: list[dict[str, Any]]
    policy_retrieval_status: str
    policy_retrieval_error: str

    assessment: dict[str, Any]
    report: str
    report_source: str
    report_error: str
