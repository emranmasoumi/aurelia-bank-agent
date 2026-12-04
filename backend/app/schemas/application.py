from datetime import date
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class ApplicationStatus(str, Enum):
    UNDER_REVIEW = "Under Review"
    DOCUMENTS_REQUIRED = "Documents Required"
    READY_FOR_DECISION = "Ready for Decision"
    COMPLETED = "Completed"


class RiskLevel(str, Enum):
    UNASSESSED = "Unassessed"
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class LoanApplication(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    applicant: str
    email: str
    loan_type: str
    requested_amount: Decimal = Field(ge=0)
    currency: str = "EUR"
    submitted_at: date
    status: ApplicationStatus
    risk_level: RiskLevel = RiskLevel.UNASSESSED
    progress: int = Field(default=0, ge=0, le=100)


class LoanApplicationList(BaseModel):
    items: list[LoanApplication]
    total: int
