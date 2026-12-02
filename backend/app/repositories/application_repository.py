from datetime import date
from decimal import Decimal

from app.schemas.application import (
    ApplicationStatus,
    LoanApplication,
    RiskLevel,
)


class ApplicationRepository:
    """Central data repository for loan applications.

    Temporary in-memory implementation.
    Will later be replaced by PostgreSQL.
    """

    def __init__(self) -> None:
        self._applications: list[LoanApplication] = [
            LoanApplication(
                id="LN-2026-0048",
                applicant="Olivia Bennett",
                email="olivia.bennett@example.com",
                loan_type="Personal Loan",
                requested_amount=Decimal("25000"),
                currency="EUR",
                submitted_at=date(2026, 11, 28),
                status=ApplicationStatus.UNDER_REVIEW,
                risk_level=RiskLevel.LOW,
                progress=75,
            ),
            LoanApplication(
                id="LN-2026-0047",
                applicant="James Anderson",
                email="james.anderson@example.com",
                loan_type="Home Loan",
                requested_amount=Decimal("185000"),
                currency="EUR",
                submitted_at=date(2026, 11, 28),
                status=ApplicationStatus.DOCUMENTS_REQUIRED,
                risk_level=RiskLevel.MEDIUM,
                progress=45,
            ),
            LoanApplication(
                id="LN-2026-0046",
                applicant="Sophia Martinez",
                email="sophia.martinez@example.com",
                loan_type="Personal Loan",
                requested_amount=Decimal("12000"),
                currency="EUR",
                submitted_at=date(2026, 11, 27),
                status=ApplicationStatus.READY_FOR_DECISION,
                risk_level=RiskLevel.LOW,
                progress=95,
            ),
            LoanApplication(
                id="LN-2026-0045",
                applicant="William Thompson",
                email="william.thompson@example.com",
                loan_type="Business Loan",
                requested_amount=Decimal("75000"),
                currency="EUR",
                submitted_at=date(2026, 11, 27),
                status=ApplicationStatus.UNDER_REVIEW,
                risk_level=RiskLevel.HIGH,
                progress=60,
            ),
            LoanApplication(
                id="LN-2026-0044",
                applicant="Isabella Wilson",
                email="isabella.wilson@example.com",
                loan_type="Auto Loan",
                requested_amount=Decimal("18000"),
                currency="EUR",
                submitted_at=date(2026, 11, 26),
                status=ApplicationStatus.COMPLETED,
                risk_level=RiskLevel.LOW,
                progress=100,
            ),
        ]

    def get_all(self) -> list[LoanApplication]:
        return list(self._applications)

    def get_by_id(self, application_id: str) -> LoanApplication | None:
        return next(
            (
                application
                for application in self._applications
                if application.id == application_id
            ),
            None,
        )


application_repository = ApplicationRepository()
