from sqlalchemy import func, select

from app.core.database import SessionLocal
from app.models.banking import Customer, CustomerLoanApplication
from app.schemas.application import (
    ApplicationStatus,
    LoanApplication,
    RiskLevel,
)


class ApplicationRepository:
    """Reads loan applications and customer data from PostgreSQL."""

    @staticmethod
    def _to_schema(
        application: CustomerLoanApplication,
        customer: Customer,
    ) -> LoanApplication:
        try:
            status = ApplicationStatus(application.application_status)
        except ValueError:
            status = ApplicationStatus.UNDER_REVIEW

        return LoanApplication(
            id=application.application_id,
            applicant=f"{customer.first_name} {customer.last_name}",
            email=customer.email,
            loan_type=application.loan_type,
            requested_amount=application.requested_amount,
            currency=application.currency,
            submitted_at=application.submitted_at,
            status=status,
            risk_level=RiskLevel.UNASSESSED,
            progress=0,
        )

    def get_all(
        self,
        limit: int = 20,
        offset: int = 0,
    ) -> list[LoanApplication]:
        statement = (
            select(CustomerLoanApplication, Customer)
            .join(
                Customer,
                Customer.customer_id == CustomerLoanApplication.customer_id,
            )
            .order_by(
                CustomerLoanApplication.submitted_at.desc(),
                CustomerLoanApplication.application_id,
            )
            .limit(limit)
            .offset(offset)
        )

        with SessionLocal() as session:
            rows = session.execute(statement).all()

        return [
            self._to_schema(application, customer)
            for application, customer in rows
        ]

    def get_by_id(self, application_id: str) -> LoanApplication | None:
        statement = (
            select(CustomerLoanApplication, Customer)
            .join(
                Customer,
                Customer.customer_id == CustomerLoanApplication.customer_id,
            )
            .where(
                CustomerLoanApplication.application_id == application_id
            )
        )

        with SessionLocal() as session:
            row = session.execute(statement).first()

        if row is None:
            return None

        application, customer = row
        return self._to_schema(application, customer)

    def get_total_count(self) -> int:
        statement = select(func.count()).select_from(
            CustomerLoanApplication
        )

        with SessionLocal() as session:
            return session.execute(statement).scalar_one()

    def get_status_counts(self) -> dict[str, int]:
        statement = (
            select(
                CustomerLoanApplication.application_status,
                func.count(),
            )
            .group_by(CustomerLoanApplication.application_status)
        )

        with SessionLocal() as session:
            rows = session.execute(statement).all()

        return {
            str(status): count
            for status, count in rows
        }


application_repository = ApplicationRepository()
