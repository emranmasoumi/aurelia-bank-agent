import os
import random
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, delete, select
from sqlalchemy.orm import sessionmaker

BACKEND_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_DIR))

from app.models.banking import (  # noqa: E402
    BankAccount,
    BankTransaction,
    Customer,
    CustomerLoanApplication,
)

load_dotenv(BACKEND_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not configured.")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)

# Six completed months: June to November 2026.
MONTHS = [
    (2026, 6), (2026, 7), (2026, 8),
    (2026, 9), (2026, 10), (2026, 11),
]

CUSTOMERS = [
    ("Olivia", "Bennett", 5200, 1700, 150, 18000, 36, "Permanent", "Software Engineer"),
    ("James", "Anderson", 4100, 1900, 650, 25000, 48, "Permanent", "Project Manager"),
    ("Sophia", "Martinez", 6200, 2100, 200, 22000, 36, "Permanent", "Accountant"),
    ("William", "Thompson", 3600, 2200, 500, 30000, 60, "Self-employed", "Business Owner"),
    ("Isabella", "Wilson", 4800, 1600, 100, 14000, 36, "Permanent", "Teacher"),
    ("Lucas", "Taylor", 2900, 1850, 550, 18000, 48, "Temporary", "Warehouse Worker"),
    ("Mia", "Brown", 7500, 2600, 400, 35000, 60, "Permanent", "Financial Analyst"),
    ("Ethan", "Davis", 3300, 2050, 700, 28000, 60, "Permanent", "Sales Representative"),
    ("Charlotte", "Miller", 4400, 1500, 0, 12000, 24, "Permanent", "Nurse"),
    ("Benjamin", "Garcia", 3900, 2400, 900, 32000, 60, "Temporary", "Construction Worker"),
    ("Amelia", "Rodriguez", 5800, 1950, 250, 20000, 36, "Permanent", "Data Analyst"),
    ("Henry", "Wilson", 2700, 1950, 600, 16000, 48, "Part-time", "Retail Assistant"),
    ("Harper", "Moore", 6800, 2300, 350, 28000, 48, "Permanent", "Architect"),
    ("Alexander", "Jackson", 3500, 2500, 800, 26000, 60, "Self-employed", "Consultant"),
    ("Evelyn", "Martin", 4600, 1750, 300, 15000, 36, "Permanent", "Pharmacist"),
    ("Daniel", "Lee", 3100, 2100, 450, 20000, 48, "Temporary", "Driver"),
    ("Abigail", "Perez", 8200, 2900, 500, 40000, 60, "Permanent", "Engineering Manager"),
    ("Matthew", "White", 4000, 1800, 100, 17000, 36, "Permanent", "Technician"),
    ("Emily", "Harris", 5400, 2000, 250, 24000, 48, "Permanent", "Marketing Specialist"),
    ("David", "Clark", 3000, 2300, 750, 22000, 60, "Self-employed", "Freelancer"),
]


def money(value):
    return Decimal(str(round(value, 2)))


def add_transaction(
    session,
    transaction_id,
    account_id,
    transaction_date,
    amount,
    transaction_type,
    category,
    description,
):
    session.add(
        BankTransaction(
            transaction_id=transaction_id,
            account_id=account_id,
            transaction_date=transaction_date,
            amount=money(amount),
            transaction_type=transaction_type,
            category=category,
            description=description,
        )
    )


def main():
    random.seed(20261204)

    with SessionLocal.begin() as session:
        # Remove only records belonging to this demo dataset.
        demo_account_ids = select(BankAccount.account_id).where(
            BankAccount.account_id.like("DEMO-ACC-%")
        )

        session.execute(
            delete(BankTransaction).where(
                BankTransaction.account_id.in_(demo_account_ids)
            )
        )
        session.execute(
            delete(CustomerLoanApplication).where(
                CustomerLoanApplication.application_id.like("DEMO-APP-%")
            )
        )
        session.execute(
            delete(BankAccount).where(
                BankAccount.account_id.like("DEMO-ACC-%")
            )
        )
        session.execute(
            delete(Customer).where(
                Customer.customer_id.like("DEMO-CUST-%")
            )
        )

        transaction_count = 0

        for index, profile in enumerate(CUSTOMERS, start=1):
            (
                first_name,
                last_name,
                income,
                expenses,
                existing_debt,
                loan_amount,
                loan_term,
                employment_status,
                occupation,
            ) = profile

            customer_id = f"DEMO-CUST-{index:03d}"
            application_id = f"DEMO-APP-{index:03d}"
            account_id = f"DEMO-ACC-{index:03d}"

            rng = random.Random(20261204 + index)

            customer = Customer(
                customer_id=customer_id,
                first_name=first_name,
                last_name=last_name,
                email=f"{first_name.lower()}.{last_name.lower()}.{index}@example.com",
                phone=f"+49151{index:07d}",
                date_of_birth=date(
                    1970 + (index % 25),
                    1 + (index % 12),
                    10 + (index % 15),
                ),
                employment_status=employment_status,
                occupation=occupation,
                employer=(
                    f"Demo Employer {index}"
                    if employment_status != "Self-employed"
                    else None
                ),
            )

            application = CustomerLoanApplication(
                application_id=application_id,
                customer_id=customer_id,
                loan_type="Personal Loan",
                requested_amount=money(loan_amount),
                currency="EUR",
                loan_term_months=loan_term,
                annual_interest_rate=money(5.5 + (index % 6) * 0.5),
                monthly_net_income=money(income),
                monthly_expenses=money(expenses),
                existing_monthly_debt=money(existing_debt),
                application_status="Under Review",
                submitted_at=date(2026, 12, 1),
            )

            account = BankAccount(
                account_id=account_id,
                customer_id=customer_id,
                bank_name="Aurelia Demo Bank",
                account_type="Current Account",
                currency="EUR",
                current_balance=money(0),
                opened_at=date(2025, 1, 1),
            )

            # Insert the customer first to satisfy foreign-key constraints.
            session.add(customer)
            session.flush()

            # These records depend on the customer.
            session.add_all([application, account])
            session.flush()

            transaction_number = 0
            net_transaction_change = 0.0
            opening_balance = income * rng.uniform(0.5, 1.5)

            for year, month in MONTHS:
                monthly_income = income * rng.uniform(0.97, 1.03)

                # Salary or self-employment income.
                transaction_number += 1
                add_transaction(
                    session,
                    f"DEMO-TXN-{index:03d}-{transaction_number:04d}",
                    account_id,
                    date(year, month, 25),
                    monthly_income,
                    "CREDIT",
                    "Salary",
                    "Monthly income",
                )
                net_transaction_change += monthly_income

                # Monthly living expenses, split into realistic categories.
                expense_items = [
                    ("Housing", expenses * 0.40, "Rent or housing payment"),
                    ("Groceries", expenses * 0.25, "Supermarket purchases"),
                    ("Utilities", expenses * 0.10, "Utilities and bills"),
                    ("Transport", expenses * 0.10, "Transport expenses"),
                    ("Healthcare", expenses * 0.05, "Healthcare expenses"),
                    ("Shopping", expenses * 0.06, "General purchases"),
                    ("Other", expenses * 0.04, "Other living expenses"),
                ]

                for category, base_amount, description in expense_items:
                    amount = base_amount * rng.uniform(0.90, 1.10)

                    transaction_number += 1
                    add_transaction(
                        session,
                        f"DEMO-TXN-{index:03d}-{transaction_number:04d}",
                        account_id,
                        date(year, month, rng.randint(2, 22)),
                        amount,
                        "DEBIT",
                        category,
                        description,
                    )
                    net_transaction_change -= amount

                # Existing debt repayment is recorded separately.
                if existing_debt > 0:
                    debt_payment = existing_debt * rng.uniform(0.97, 1.03)

                    transaction_number += 1
                    add_transaction(
                        session,
                        f"DEMO-TXN-{index:03d}-{transaction_number:04d}",
                        account_id,
                        date(year, month, 27),
                        debt_payment,
                        "DEBIT",
                        "Debt Repayment",
                        "Existing credit or loan repayment",
                    )
                    net_transaction_change -= debt_payment

                # Occasional additional income.
                if index % 4 == 0:
                    bonus = income * rng.uniform(0.05, 0.12)

                    transaction_number += 1
                    add_transaction(
                        session,
                        f"DEMO-TXN-{index:03d}-{transaction_number:04d}",
                        account_id,
                        date(year, month, 15),
                        bonus,
                        "CREDIT",
                        "Other Income",
                        "Occasional additional income",
                    )
                    net_transaction_change += bonus

            account.current_balance = money(
                opening_balance + net_transaction_change
            )

            transaction_count += transaction_number

        print("Demo data successfully seeded.")
        print(f"Customers: {len(CUSTOMERS)}")
        print(f"Loan applications: {len(CUSTOMERS)}")
        print(f"Bank accounts: {len(CUSTOMERS)}")
        print(f"Transactions: {transaction_count}")
        print("Transaction period: June-November 2026")
        print("Currency: EUR")
        print("All records use the DEMO- prefix.")

    engine.dispose()


if __name__ == "__main__":
    main()
