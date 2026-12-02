from app.repositories.application_repository import application_repository
from app.schemas.dashboard import (
    AgentActivityItem,
    DashboardStats,
    LoanStatusSegment,
)


class DashboardRepository:
    """Provides aggregated dashboard data."""

    def get_stats(self) -> DashboardStats:
        return DashboardStats(
            total_applications=248,
            under_review=86,
            pending_documents=32,
            ready_for_decision=24,
        )

    def get_loan_status_segments(self) -> list[LoanStatusSegment]:
        return [
            LoanStatusSegment(label="Under Review", count=86),
            LoanStatusSegment(label="Documents Required", count=32),
            LoanStatusSegment(label="Ready for Decision", count=24),
            LoanStatusSegment(label="Completed", count=106),
        ]

    def get_recent_applications(self):
        return application_repository.get_all()[:5]

    def get_agent_activities(self) -> list[AgentActivityItem]:
        return [
            AgentActivityItem(
                id="ACT-001",
                title="Document verification completed",
                description="Income statement verified for LN-2026-0048",
                timestamp="2 minutes ago",
                status="completed",
            ),
            AgentActivityItem(
                id="ACT-002",
                title="Financial assessment running",
                description="Calculating debt-to-income ratio",
                timestamp="5 minutes ago",
                status="running",
            ),
            AgentActivityItem(
                id="ACT-003",
                title="Additional documents requested",
                description="Proof of employment required for LN-2026-0047",
                timestamp="18 minutes ago",
                status="pending",
            ),
            AgentActivityItem(
                id="ACT-004",
                title="Policy knowledge retrieved",
                description="Relevant lending policy sections identified",
                timestamp="32 minutes ago",
                status="completed",
            ),
        ]


dashboard_repository = DashboardRepository()
