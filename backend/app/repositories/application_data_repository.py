from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.banking import (
    BankAccount,
    BankTransaction,
    Customer,
    CustomerLoanApplication,
)


class ApplicationDataRepository:
    """Loads the complete synthetic banking dataset for one application."""

    def get_assessment_data(self, application_id: str) -> dict | None:
        with SessionLocal() as session:
            row = session.execute(
                select(CustomerLoanApplication, Customer)
                .join(
                    Customer,
                    Customer.customer_id == CustomerLoanApplication.customer_id,
                )
                .where(
                    CustomerLoanApplication.application_id == application_id
                )
            ).first()

            if row is None:
                return None

            application, customer = row

            account = session.execute(
                select(BankAccount).where(
                    BankAccount.customer_id == customer.customer_id
                )
            ).scalar_one_or_none()

            if account is None:
                return None

            transactions = session.execute(
                select(BankTransaction)
                .where(BankTransaction.account_id == account.account_id)
                .order_by(
                    BankTransaction.transaction_date,
                    BankTransaction.transaction_id,
                )
            ).scalars().all()

            return {
                "application": {
                    "id": application.application_id,
                    "applicant": (
                        f"{customer.first_name} {customer.last_name}"
                    ),
                    "customer_id": customer.customer_id,
                    "loan_type": application.loan_type,
                    "requested_amount": float(application.requested_amount),
                    "currency": application.currency,
                    "loan_term_months": application.loan_term_months,
                    "annual_interest_rate": float(
                        application.annual_interest_rate
                    ),
                    "submitted_at": application.submitted_at.isoformat(),
                },
                "financial_data": {
                    "monthly_income": float(application.monthly_net_income),
                    "monthly_expenses": float(application.monthly_expenses),
                    "existing_monthly_debt": float(
                        application.existing_monthly_debt
                    ),
                    "annual_interest_rate": float(
                        application.annual_interest_rate
                    ),
                    "loan_term_months": application.loan_term_months,
                },
                "customer_profile": {
                    "employment_status": customer.employment_status,
                    "occupation": customer.occupation,
                    "employer": customer.employer,
                },
                "account": {
                    "account_id": account.account_id,
                    "bank_name": account.bank_name,
                    "account_type": account.account_type,
                    "currency": account.currency,
                    "current_balance": float(account.current_balance),
                    "opened_at": account.opened_at.isoformat(),
                },
                "transactions": [
                    {
                        "transaction_id": item.transaction_id,
                        "date": item.transaction_date.isoformat(),
                        "amount": float(item.amount),
                        "type": item.transaction_type.upper(),
                        "category": item.category,
                        "description": item.description,
                    }
                    for item in transactions
                ],
            }


application_data_repository = ApplicationDataRepository()
