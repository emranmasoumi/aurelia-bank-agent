import type {
  AgentActivityItem,
  DashboardData,
  LoanApplication,
  LoanStatusSegment,
} from '../types/dashboard'

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'

// Backend response types (snake_case)

interface ApiLoanApplication {
  id: string
  applicant: string
  email: string
  loan_type: string
  requested_amount: string
  currency: string
  submitted_at: string
  status: LoanApplication['status']
  risk_level: LoanApplication['riskLevel']
  progress: number
}

interface ApiDashboardResponse {
  stats: {
    total_applications: number
    under_review: number
    pending_documents: number
    ready_for_decision: number
  }
  loan_status_segments: {
    label: string
    count: number
  }[]
  recent_applications: ApiLoanApplication[]
  agent_activities: AgentActivityItem[]
}

const statusColors: Record<string, string> = {
  'Under Review': '#0070AD',
  'Documents Required': '#F4A340',
  'Ready for Decision': '#12ABDB',
  Completed: '#25A879',
}

async function request<T>(endpoint: string): Promise<T> {
  let response: Response

  try {
    response = await fetch(`${API_BASE_URL}${endpoint}`)
  } catch {
    throw new Error(
      'Unable to connect to Aurelia API. Please check that the backend is running.',
    )
  }

  if (!response.ok) {
    throw new Error(
      `API request failed: ${response.status} ${response.statusText}`,
    )
  }

  return response.json() as Promise<T>
}

function mapApplication(
  application: ApiLoanApplication,
): LoanApplication {
  return {
    id: application.id,
    applicant: application.applicant,
    email: application.email,
    loanType: application.loan_type,
    requestedAmount: Number(application.requested_amount),
    currency: application.currency,
    submittedAt: application.submitted_at,
    status: application.status,
    riskLevel: application.risk_level,
    progress: application.progress,
  }
}

export async function fetchDashboard(): Promise<DashboardData> {
  const response = await request<ApiDashboardResponse>('/dashboard')

  const loanStatusSegments: LoanStatusSegment[] =
    response.loan_status_segments.map((segment) => ({
      label: segment.label,
      count: segment.count,
      color: statusColors[segment.label] ?? '#94A3B8',
    }))

  return {
    stats: {
      totalApplications: response.stats.total_applications,
      underReview: response.stats.under_review,
      pendingDocuments: response.stats.pending_documents,
      readyForDecision: response.stats.ready_for_decision,
    },
    loanStatusSegments,
    recentApplications: response.recent_applications.map(mapApplication),
    agentActivities: response.agent_activities,
  }
}
