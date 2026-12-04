from app.repositories.application_repository import application_repository
from app.schemas.dashboard import (
    AgentActivityItem,
    DashboardStats,
    LoanStatusSegment,
)


class DashboardRepository:
    """Builds dashboard data from the live application database."""

    def get_stats(self) -> DashboardStats:
        counts = application_repository.get_status_counts()

        return DashboardStats(
            total_applications=application_repository.get_total_count(),
            under_review=counts.get("Under Review", 0),
            pending_documents=counts.get("Documents Required", 0),
            ready_for_decision=counts.get("Ready for Decision", 0),
        )

    def get_loan_status_segments(self) -> list[LoanStatusSegment]:
        counts = application_repository.get_status_counts()

        labels = [
            "Under Review",
            "Documents Required",
            "Ready for Decision",
            "Completed",
        ]

        return [
            LoanStatusSegment(
                label=label,
                count=counts.get(label, 0),
            )
            for label in labels
        ]

    def get_recent_applications(self):
        return application_repository.get_all(limit=20, offset=0)

    def get_agent_activities(self) -> list[AgentActivityItem]:
        # Activity events will be returned here once real agent executions
        # are persisted. Do not display fabricated activity.
        return []


dashboard_repository = DashboardRepository()
