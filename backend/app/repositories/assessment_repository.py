from uuid import uuid4

from sqlalchemy import desc, select

from app.core.database import SessionLocal
from app.models.assessment import LoanAssessment, LoanReview


class AssessmentRepository:
    def create_assessment(self, application_id: str, result: dict) -> dict:
        assessment = result["assessment"]

        record = LoanAssessment(
            assessment_id=f"ASMT-{uuid4().hex[:16].upper()}",
            application_id=application_id,
            risk_level=assessment["risk_level"],
            assessment_status=assessment["status"],
            financial_metrics=assessment["financial_metrics"],
            findings=assessment["findings"],
            policy_sources=result.get("policy_sources", []),
            policy_retrieval_status=result.get(
                "policy_retrieval_status", "not_run"
            ),
            report=result.get("report", ""),
            report_source=result.get("report_source", "python_fallback"),
        )

        with SessionLocal.begin() as session:
            session.add(record)
            session.flush()
            return self._assessment_to_dict(record)

    def get_latest(self, application_id: str) -> dict | None:
        with SessionLocal() as session:
            record = session.execute(
                select(LoanAssessment)
                .where(LoanAssessment.application_id == application_id)
                .order_by(desc(LoanAssessment.created_at))
                .limit(1)
            ).scalar_one_or_none()

            if record is None:
                return None

            result = self._assessment_to_dict(record)

            reviews = session.execute(
                select(LoanReview)
                .where(LoanReview.assessment_id == record.assessment_id)
                .order_by(desc(LoanReview.created_at))
            ).scalars().all()

            result["reviews"] = [
                self._review_to_dict(review) for review in reviews
            ]

            return result

    def create_review(
        self,
        assessment_id: str,
        reviewer_name: str,
        decision: str,
        comments: str,
    ) -> dict | None:
        with SessionLocal.begin() as session:
            assessment = session.get(LoanAssessment, assessment_id)
            if assessment is None:
                return None

            review = LoanReview(
                review_id=f"REV-{uuid4().hex[:16].upper()}",
                assessment_id=assessment_id,
                reviewer_name=reviewer_name,
                decision=decision,
                comments=comments,
            )
            session.add(review)
            session.flush()

            return self._review_to_dict(review)

    @staticmethod
    def _assessment_to_dict(record: LoanAssessment) -> dict:
        return {
            "assessment_id": record.assessment_id,
            "application_id": record.application_id,
            "risk_level": record.risk_level,
            "status": record.assessment_status,
            "financial_metrics": record.financial_metrics,
            "findings": record.findings,
            "policy_sources": record.policy_sources,
            "policy_retrieval_status": record.policy_retrieval_status,
            "report": record.report,
            "report_source": record.report_source,
            "created_at": (
                record.created_at.isoformat()
                if record.created_at else None
            ),
        }

    @staticmethod
    def _review_to_dict(record: LoanReview) -> dict:
        return {
            "review_id": record.review_id,
            "assessment_id": record.assessment_id,
            "reviewer_name": record.reviewer_name,
            "decision": record.decision,
            "comments": record.comments,
            "created_at": (
                record.created_at.isoformat()
                if record.created_at else None
            ),
        }


assessment_repository = AssessmentRepository()
