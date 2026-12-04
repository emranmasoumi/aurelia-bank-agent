from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AssessmentApplicationInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    applicant: str = Field(min_length=1)
    loan_type: str = Field(min_length=1)
    requested_amount: float = Field(gt=0)


class FinancialDataInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    monthly_income: float = Field(gt=0)
    monthly_expenses: float = Field(ge=0)
    existing_monthly_debt: float = Field(ge=0)
    annual_interest_rate: float = Field(ge=0, le=100)
    loan_term_months: int = Field(ge=1, le=360)


class LoanAssessmentRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    application: AssessmentApplicationInput
    financial_data: FinancialDataInput
    documents_received: list[str] = Field(default_factory=list)


class PolicySource(BaseModel):
    model_config = ConfigDict(extra="ignore")

    chunk_id: str
    document_id: str
    title: str
    version: str
    status: str
    source_type: str
    page: int | None = None
    section: str | None = None
    similarity: float | None = None


class LoanAssessmentResponse(BaseModel):
    assessment: dict[str, Any]
    report: str

    report_source: str
    report_error: str = ""

    monthly_payment: float | None = None
    dti_ratio: float | None = None
    missing_documents: list[str] = Field(default_factory=list)

    policy_retrieval_status: str = "not_run"
    policy_retrieval_error: str = ""
    policy_sources: list[PolicySource] = Field(default_factory=list)

    errors: list[str] = Field(default_factory=list)
