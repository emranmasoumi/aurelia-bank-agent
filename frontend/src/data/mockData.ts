import type {
  AgentActivityItem,
  DashboardStats,
  LoanApplication,
  LoanStatusSegment,
} from '../types/dashboard'

export const dashboardStats: DashboardStats = {
  totalApplications: 248,
  underReview: 86,
  pendingDocuments: 32,
  readyForDecision: 24,
}

export const loanApplications: LoanApplication[] = [
  {
    id: 'LN-2026-0048',
    applicant: 'Olivia Bennett',
    email: 'olivia.bennett@example.com',
    loanType: 'Personal Loan',
    requestedAmount: 25000,
    currency: 'EUR',
    submittedAt: 'Nov 28, 2026',
    status: 'Under Review',
    riskLevel: 'Low',
    progress: 75,
  },
  {
    id: 'LN-2026-0047',
    applicant: 'James Anderson',
    email: 'james.anderson@example.com',
    loanType: 'Home Loan',
    requestedAmount: 185000,
    currency: 'EUR',
    submittedAt: 'Nov 28, 2026',
    status: 'Documents Required',
    riskLevel: 'Medium',
    progress: 45,
  },
  {
    id: 'LN-2026-0046',
    applicant: 'Sophia Martinez',
    email: 'sophia.martinez@example.com',
    loanType: 'Personal Loan',
    requestedAmount: 12000,
    currency: 'EUR',
    submittedAt: 'Nov 27, 2026',
    status: 'Ready for Decision',
    riskLevel: 'Low',
    progress: 95,
  },
  {
    id: 'LN-2026-0045',
    applicant: 'William Thompson',
    email: 'william.thompson@example.com',
    loanType: 'Business Loan',
    requestedAmount: 75000,
    currency: 'EUR',
    submittedAt: 'Nov 27, 2026',
    status: 'Under Review',
    riskLevel: 'High',
    progress: 60,
  },
  {
    id: 'LN-2026-0044',
    applicant: 'Isabella Wilson',
    email: 'isabella.wilson@example.com',
    loanType: 'Auto Loan',
    requestedAmount: 18000,
    currency: 'EUR',
    submittedAt: 'Nov 26, 2026',
    status: 'Completed',
    riskLevel: 'Low',
    progress: 100,
  },
]

export const loanStatusSegments: LoanStatusSegment[] = [
  { label: 'Under Review', count: 86, color: '#0070AD' },
  { label: 'Documents Required', count: 32, color: '#F4A340' },
  { label: 'Ready for Decision', count: 24, color: '#12ABDB' },
  { label: 'Completed', count: 106, color: '#25A879' },
]

export const agentActivities: AgentActivityItem[] = [
  {
    id: 'ACT-001',
    title: 'Document verification completed',
    description: 'Income statement verified for LN-2026-0048',
    timestamp: '2 minutes ago',
    status: 'completed',
  },
  {
    id: 'ACT-002',
    title: 'Financial assessment running',
    description: 'Calculating debt-to-income ratio',
    timestamp: '5 minutes ago',
    status: 'running',
  },
  {
    id: 'ACT-003',
    title: 'Additional documents requested',
    description: 'Proof of employment required for LN-2026-0047',
    timestamp: '18 minutes ago',
    status: 'pending',
  },
  {
    id: 'ACT-004',
    title: 'Policy knowledge retrieved',
    description: 'Relevant lending policy sections identified',
    timestamp: '32 minutes ago',
    status: 'completed',
  },
]
