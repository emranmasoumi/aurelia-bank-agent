from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Date,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.rag.database import Base


class Customer(Base):
    __tablename__ = "customers"

    customer_id: Mapped[str] = mapped_column(String(30), primary_key=True)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    phone: Mapped[str | None] = mapped_column(String(30))
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)

    employment_status: Mapped[str] = mapped_column(String(50), nullable=False)
    occupation: Mapped[str] = mapped_column(String(100), nullable=False)
    employer: Mapped[str | None] = mapped_column(String(150))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class CustomerLoanApplication(Base):
    __tablename__ = "loan_applications"

    application_id: Mapped[str] = mapped_column(String(30), primary_key=True)
    customer_id: Mapped[str] = mapped_column(
        ForeignKey("customers.customer_id"), nullable=False
    )

    loan_type: Mapped[str] = mapped_column(String(50), nullable=False)
    requested_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )
    currency: Mapped[str] = mapped_column(
        String(3), nullable=False, default="EUR"
    )
    loan_term_months: Mapped[int] = mapped_column(nullable=False)
    annual_interest_rate: Mapped[Decimal] = mapped_column(
        Numeric(5, 2), nullable=False
    )

    monthly_net_income: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )
    monthly_expenses: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )
    existing_monthly_debt: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    application_status: Mapped[str] = mapped_column(
        String(40), nullable=False, default="Under Review"
    )
    submitted_at: Mapped[date] = mapped_column(Date, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    __table_args__ = (
        Index("ix_loan_applications_customer_id", "customer_id"),
    )


class BankAccount(Base):
    __tablename__ = "bank_accounts"

    account_id: Mapped[str] = mapped_column(String(30), primary_key=True)
    customer_id: Mapped[str] = mapped_column(
        ForeignKey("customers.customer_id"), nullable=False
    )

    bank_name: Mapped[str] = mapped_column(String(100), nullable=False)
    account_type: Mapped[str] = mapped_column(String(50), nullable=False)
    currency: Mapped[str] = mapped_column(
        String(3), nullable=False, default="EUR"
    )
    current_balance: Mapped[Decimal] = mapped_column(
        Numeric(14, 2), nullable=False
    )
    opened_at: Mapped[date] = mapped_column(Date, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    __table_args__ = (
        Index("ix_bank_accounts_customer_id", "customer_id"),
    )


class BankTransaction(Base):
    __tablename__ = "bank_transactions"

    transaction_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    account_id: Mapped[str] = mapped_column(
        ForeignKey("bank_accounts.account_id"), nullable=False
    )

    transaction_date: Mapped[date] = mapped_column(Date, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    transaction_type: Mapped[str] = mapped_column(String(20), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    __table_args__ = (
        Index("ix_bank_transactions_account_date", "account_id", "transaction_date"),
    )
