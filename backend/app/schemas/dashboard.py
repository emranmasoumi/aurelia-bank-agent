from typing import Literal

from pydantic import BaseModel

from app.schemas.application import LoanApplication


class DashboardStats(BaseModel):
    total_applications: int
    under_review: int
    pending_documents: int
    ready_for_decision: int


class LoanStatusSegment(BaseModel):
    label: str
    count: int


class AgentActivityItem(BaseModel):
    id: str
    title: str
    description: str
    timestamp: str
    status: Literal["completed", "running", "pending"]


class DashboardResponse(BaseModel):
    stats: DashboardStats
    loan_status_segments: list[LoanStatusSegment]
    recent_applications: list[LoanApplication]
    agent_activities: list[AgentActivityItem]
