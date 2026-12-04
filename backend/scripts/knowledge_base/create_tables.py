import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

BACKEND_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_DIR))

from app.rag.database import Base  # noqa: E402
from app.models.assessment import LoanAssessment, LoanReview  # noqa: E402, F401
from app.models.banking import (  # noqa: E402, F401
    Customer,
    CustomerLoanApplication,
    BankAccount,
    BankTransaction,
)


EXPECTED_TABLES = [
    "knowledge_documents",
    "knowledge_chunks",
    "customers",
    "loan_applications",
    "bank_accounts",
    "bank_transactions",
    "loan_assessments",
    "loan_reviews",
]


def main():
    load_dotenv(BACKEND_DIR / ".env")

    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured.")

    engine = create_engine(database_url, pool_pre_ping=True)

    try:
        Base.metadata.create_all(engine)

        with engine.connect() as connection:
            tables = connection.execute(
                text("""
                    SELECT tablename
                    FROM pg_tables
                    WHERE schemaname = 'public'
                    ORDER BY tablename
                """)
            ).scalars().all()

        print("Database tables created/verified:")

        for table in EXPECTED_TABLES:
            if table in tables:
                print(f" - {table}: OK")
            else:
                raise RuntimeError(f"Expected table is missing: {table}")

        print("\nSchema initialization: PASSED")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
