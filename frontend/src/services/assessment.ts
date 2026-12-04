const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'

export interface FinancialMetrics {
  currency: string
  requested_amount: number
  loan_term_months: number
  annual_interest_rate: number
  estimated_monthly_payment: number
  declared_monthly_income: number
  declared_monthly_expenses: number
  existing_monthly_debt_declared: number
  dti_ratio: number
  transaction_count: number
  months_analysed: number
  average_monthly_credits: number
  average_monthly_salary: number
  average_monthly_other_income: number
  average_monthly_debits: number
  average_monthly_living_expenses: number
  average_monthly_debt_repayments: number
  average_monthly_net_cashflow: number
  income_variance_percent: number
  expense_variance_percent: number
  current_account_balance: number
  employment_status: string
  monthly_cashflow: {
    month: string
    credits: number
    debits: number
    net_cashflow: number
  }[]
}

export interface AssessmentReview {
  review_id: string
  assessment_id: string
  reviewer_name: string
  decision: string
  comments: string
  created_at: string | null
}

export interface AssessmentResult {
  assessment_id: string
  application_id: string
  risk_level: 'Green' | 'Amber' | 'Red'
  status: string
  financial_metrics: FinancialMetrics
  findings: string[]
  policy_sources: {
    document_id: string
    title: string
    version: string
    status: string
    source_type: string
    page: number | null
    section: string | null
    chunk_id: string
    similarity: number
  }[]
  policy_retrieval_status: string
  report: string
  report_source: string
  created_at: string | null
  reviews?: AssessmentReview[]
}

async function request<T>(
  endpoint: string,
  options: RequestInit = {},
): Promise<T> {
  let response: Response

  try {
    response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    })
  } catch {
    throw new Error(
      'Unable to connect to Aurelia API. Check that the backend is running.',
    )
  }

  if (!response.ok) {
    let detail = `${response.status} ${response.statusText}`
    try {
      const body = await response.json()
      if (typeof body.detail === 'string') detail = body.detail
      else if (body.detail?.message) detail = body.detail.message
    } catch {
      // Keep the HTTP status message.
    }
    throw new Error(detail)
  }

  return response.json() as Promise<T>
}

export function runAssessment(
  applicationId: string,
): Promise<AssessmentResult> {
  return request(
    `/assessments/applications/${encodeURIComponent(applicationId)}/run`,
    { method: 'POST' },
  )
}

export function fetchLatestAssessment(
  applicationId: string,
): Promise<AssessmentResult> {
  return request(
    `/assessments/applications/${encodeURIComponent(applicationId)}/latest`,
  )
}

export function submitAssessmentReview(
  assessmentId: string,
  payload: {
    reviewer_name: string
    decision: 'approve' | 'request_information' | 'reject' | 'defer'
    comments: string
  },
): Promise<AssessmentReview> {
  return request(
    `/assessments/${encodeURIComponent(assessmentId)}/review`,
    {
      method: 'POST',
      body: JSON.stringify(payload),
    },
  )
}
