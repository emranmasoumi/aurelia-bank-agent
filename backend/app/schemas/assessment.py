from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class AssessmentRunResponse(BaseModel):
    assessment_id: str
    application_id: str
    risk_level: str
    status: str
    financial_metrics: dict[str, Any]
    findings: list[str]
    policy_sources: list[dict[str, Any]]
    policy_retrieval_status: str
    report: str
    report_source: str
    created_at: str | None = None


class AssessmentReviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reviewer_name: str = Field(min_length=2, max_length=120)
    decision: Literal[
        "approve",
        "request_information",
        "reject",
        "defer",
    ]
    comments: str = Field(default="", max_length=4000)


class AssessmentReviewResponse(BaseModel):
    review_id: str
    assessment_id: str
    reviewer_name: str
    decision: str
    comments: str
    created_at: str | None = None


class AssessmentDetailResponse(AssessmentRunResponse):
    reviews: list[AssessmentReviewResponse] = Field(default_factory=list)
