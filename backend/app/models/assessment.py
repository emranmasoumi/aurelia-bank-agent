from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.rag.database import Base


class LoanAssessment(Base):
    __tablename__ = "loan_assessments"

    assessment_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    application_id: Mapped[str] = mapped_column(
        ForeignKey("loan_applications.application_id"),
        nullable=False,
        index=True,
    )
    risk_level: Mapped[str] = mapped_column(String(20), nullable=False)
    assessment_status: Mapped[str] = mapped_column(String(40), nullable=False)
    financial_metrics: Mapped[dict] = mapped_column(JSON, nullable=False)
    findings: Mapped[list] = mapped_column(JSON, nullable=False)
    policy_sources: Mapped[list] = mapped_column(JSON, nullable=False)
    policy_retrieval_status: Mapped[str] = mapped_column(
        String(40), nullable=False
    )
    report: Mapped[str] = mapped_column(Text, nullable=False)
    report_source: Mapped[str] = mapped_column(String(40), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


class LoanReview(Base):
    __tablename__ = "loan_reviews"

    review_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    assessment_id: Mapped[str] = mapped_column(
        ForeignKey("loan_assessments.assessment_id"),
        nullable=False,
        index=True,
    )
    reviewer_name: Mapped[str] = mapped_column(String(120), nullable=False)
    decision: Mapped[str] = mapped_column(String(40), nullable=False)
    comments: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
