from app.repositories.dashboard_repository import dashboard_repository
from app.schemas.dashboard import DashboardResponse


class DashboardService:

    def get_dashboard(self) -> DashboardResponse:
        return DashboardResponse(
            stats=dashboard_repository.get_stats(),
            loan_status_segments=dashboard_repository.get_loan_status_segments(),
            recent_applications=dashboard_repository.get_recent_applications(),
            agent_activities=dashboard_repository.get_agent_activities(),
        )


dashboard_service = DashboardService()
