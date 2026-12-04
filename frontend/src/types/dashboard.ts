export type ApplicationStatus =
  | 'Under Review'
  | 'Documents Required'
  | 'Ready for Decision'
  | 'Completed'

export type RiskLevel = 'Unassessed' | 'Low' | 'Medium' | 'High'

export interface LoanApplication {
  id: string
  applicant: string
  email: string
  loanType: string
  requestedAmount: number
  currency: string
  submittedAt: string
  status: ApplicationStatus
  riskLevel: RiskLevel
  progress: number
}

export interface DashboardStats {
  totalApplications: number
  underReview: number
  pendingDocuments: number
  readyForDecision: number
}

export interface AgentActivityItem {
  id: string
  title: string
  description: string
  timestamp: string
  status: 'completed' | 'running' | 'pending'
}

export interface LoanStatusSegment {
  label: string
  count: number
  color: string
}

export interface DashboardData {
  stats: DashboardStats
  loanStatusSegments: LoanStatusSegment[]
  recentApplications: LoanApplication[]
  agentActivities: AgentActivityItem[]
}
