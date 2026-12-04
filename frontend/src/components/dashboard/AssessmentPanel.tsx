import { useEffect, useState } from 'react'
import {
  Activity,
  AlertCircle,
  CheckCircle2,
  FileText,
  LoaderCircle,
  Play,
  ShieldCheck,
} from 'lucide-react'

import {
  fetchLatestAssessment,
  runAssessment,
  submitAssessmentReview,
} from '../../services/assessment'
import type { AssessmentResult } from '../../services/assessment'

interface Props {
  applicationId: string
}

const money = (value: number, currency = 'EUR') =>
  new Intl.NumberFormat('en-IE', {
    style: 'currency',
    currency,
    maximumFractionDigits: 2,
  }).format(value)

const riskStyles: Record<string, string> = {
  Green: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  Amber: 'bg-amber-50 text-amber-700 border-amber-200',
  Red: 'bg-red-50 text-red-700 border-red-200',
}

const decisionLabels: Record<string, string> = {
  approve: 'Approve',
  request_information: 'Request information',
  reject: 'Reject',
  defer: 'Defer decision',
}

export default function AssessmentPanel({ applicationId }: Props) {
  const [assessment, setAssessment] = useState<AssessmentResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [running, setRunning] = useState(false)
  const [error, setError] = useState('')
  const [reviewer, setReviewer] = useState('Credit Analyst')
  const [decision, setDecision] = useState<
    'approve' | 'request_information' | 'reject' | 'defer'
  >('defer')
  const [comments, setComments] = useState('')
  const [savingReview, setSavingReview] = useState(false)
  const [reviewMessage, setReviewMessage] = useState('')

  async function loadLatest() {
    setLoading(true)
    setError('')
    try {
      const result = await fetchLatestAssessment(applicationId)
      setAssessment(result)
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Unable to load assessment.'
      if (!message.includes('404')) setError(message)
      setAssessment(null)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    let active = true

    async function load() {
      try {
        const result = await fetchLatestAssessment(applicationId)

        if (active) {
          setAssessment(result)
        }
      } catch (err) {
        const message =
          err instanceof Error ? err.message : 'Unable to load assessment.'

        if (active) {
          if (!message.includes('404')) setError(message)
          setAssessment(null)
        }
      } finally {
        if (active) setLoading(false)
      }
    }

    void load()

    return () => {
      active = false
    }
  }, [applicationId])

  async function handleRun() {
    setRunning(true)
    setError('')
    setReviewMessage('')
    try {
      const result = await runAssessment(applicationId)
      setAssessment({ ...result, reviews: [] })
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Assessment failed.')
    } finally {
      setRunning(false)
    }
  }

  async function handleReview(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!assessment) return

    setSavingReview(true)
    setError('')
    setReviewMessage('')

    try {
      await submitAssessmentReview(assessment.assessment_id, {
        reviewer_name: reviewer,
        decision,
        comments,
      })
      setReviewMessage('Human review saved successfully.')
      setComments('')
      await loadLatest()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to save review.')
    } finally {
      setSavingReview(false)
    }
  }

  const metrics = assessment?.financial_metrics

  return (
    <section className="mt-6 border-t border-slate-200 pt-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3 className="flex items-center gap-2 text-sm font-semibold text-[#102A43]">
            <Activity size={16} />
            AI-assisted assessment
          </h3>
          <p className="mt-1 text-[11px] text-slate-500">
            Uses six months of synthetic banking transactions and the demo credit policy.
          </p>
        </div>

        <button
          type="button"
          onClick={handleRun}
          disabled={running}
          className="flex items-center gap-2 rounded-lg bg-[#0070AD] px-4 py-2.5 text-xs font-semibold text-white transition hover:bg-[#005D91] disabled:cursor-not-allowed disabled:opacity-60"
        >
          {running ? (
            <LoaderCircle size={14} className="animate-spin" />
          ) : (
            <Play size={14} />
          )}
          {running ? 'Running assessment...' : assessment ? 'Run again' : 'Run AI assessment'}
        </button>
      </div>

      {error && (
        <div role="alert" className="mt-4 rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-700">
          {error}
        </div>
      )}

      {loading && !assessment && (
        <div className="mt-4 flex items-center gap-2 text-xs text-slate-500">
          <LoaderCircle size={14} className="animate-spin" />
          Loading latest assessment...
        </div>
      )}

      {!assessment && !loading && !running && (
        <div className="mt-4 rounded-lg border border-dashed border-slate-300 bg-slate-50 p-4 text-xs text-slate-500">
          No assessment has been generated for this application yet.
        </div>
      )}

      {assessment && metrics && (
        <>
          <div className="mt-5 flex flex-wrap items-center justify-between gap-3">
            <div>
              <p className="text-[10px] uppercase tracking-wide text-slate-400">
                Assessment risk category
              </p>
              <span className={`mt-1 inline-flex rounded-full border px-3 py-1 text-xs font-semibold ${riskStyles[assessment.risk_level] ?? riskStyles.Amber}`}>
                {assessment.risk_level}
              </span>
            </div>
            <div className="text-right">
              <p className="text-[10px] text-slate-400">Assessment ID</p>
              <p className="mt-1 text-xs font-medium text-slate-600">
                {assessment.assessment_id}
              </p>
            </div>
          </div>

          <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-3">
            {[
              ['Estimated monthly payment', money(metrics.estimated_monthly_payment, metrics.currency)],
              ['Debt-to-income ratio', `${metrics.dti_ratio.toFixed(2)}%`],
              ['Average monthly credits', money(metrics.average_monthly_credits, metrics.currency)],
              ['Average living expenses', money(metrics.average_monthly_living_expenses, metrics.currency)],
              ['Average net cash flow', money(metrics.average_monthly_net_cashflow, metrics.currency)],
              ['Current account balance', money(metrics.current_account_balance, metrics.currency)],
            ].map(([label, value]) => (
              <div key={label} className="rounded-lg bg-slate-50 p-3">
                <p className="text-[10px] text-slate-400">{label}</p>
                <p className="mt-1 text-sm font-semibold text-[#102A43]">{value}</p>
              </div>
            ))}
          </div>

          <div className="mt-5">
            <h4 className="flex items-center gap-2 text-xs font-semibold text-[#102A43]">
              <AlertCircle size={14} />
              Assessment findings
            </h4>
            <ul className="mt-2 space-y-2">
              {assessment.findings.map((finding, index) => (
                <li key={index} className="flex gap-2 text-xs leading-relaxed text-slate-600">
                  <span className="mt-1 text-[#0070AD]">•</span>
                  <span>{finding}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="mt-5">
            <h4 className="flex items-center gap-2 text-xs font-semibold text-[#102A43]">
              <Activity size={14} />
              Monthly cash flow
            </h4>
            <div className="mt-2 overflow-x-auto rounded-lg border border-slate-200">
              <table className="w-full text-left text-[11px]">
                <thead className="bg-slate-50 text-slate-500">
                  <tr>
                    <th className="px-3 py-2 font-medium">Month</th>
                    <th className="px-3 py-2 text-right font-medium">Credits</th>
                    <th className="px-3 py-2 text-right font-medium">Debits</th>
                    <th className="px-3 py-2 text-right font-medium">Net</th>
                  </tr>
                </thead>
                <tbody>
                  {metrics.monthly_cashflow.map((month) => (
                    <tr key={month.month} className="border-t border-slate-100">
                      <td className="px-3 py-2 text-slate-600">{month.month}</td>
                      <td className="px-3 py-2 text-right text-slate-600">{money(month.credits, metrics.currency)}</td>
                      <td className="px-3 py-2 text-right text-slate-600">{money(month.debits, metrics.currency)}</td>
                      <td className={`px-3 py-2 text-right font-medium ${month.net_cashflow < 0 ? 'text-red-600' : 'text-emerald-700'}`}>
                        {money(month.net_cashflow, metrics.currency)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="mt-2 text-[10px] text-slate-400">
              {metrics.transaction_count} transactions across {metrics.months_analysed} months.
              Debt repayments are reported separately from living expenses.
            </p>
          </div>

          <div className="mt-5">
            <h4 className="flex items-center gap-2 text-xs font-semibold text-[#102A43]">
              <FileText size={14} />
              Credit policy references
            </h4>
            {assessment.policy_sources.length ? (
              <ul className="mt-2 space-y-2">
                {assessment.policy_sources.map((source) => (
                  <li key={source.chunk_id} className="rounded-lg border border-slate-200 p-3 text-[11px]">
                    <p className="font-semibold text-slate-700">{source.title}</p>
                    <p className="mt-1 text-slate-500">
                      {source.document_id} · v{source.version} · Page {source.page ?? 'N/A'} · {source.section ?? 'Section not specified'}
                    </p>
                    <p className="mt-1 text-slate-400">
                      Status: {source.status} · Similarity: {source.similarity.toFixed(3)}
                    </p>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="mt-2 text-xs text-slate-500">
                No policy references were retrieved. Status: {assessment.policy_retrieval_status}.
              </p>
            )}
          </div>

          <div className="mt-5">
            <h4 className="flex items-center gap-2 text-xs font-semibold text-[#102A43]">
              <FileText size={14} />
              Assessment report
            </h4>
            <pre className="mt-2 max-h-80 overflow-auto whitespace-pre-wrap rounded-lg bg-slate-50 p-4 text-[10px] leading-relaxed text-slate-600">
              {assessment.report}
            </pre>
            <p className="mt-2 text-[10px] text-slate-400">
              Report generated by: {assessment.report_source}
            </p>
          </div>

          <div className="mt-5 rounded-lg border border-amber-200 bg-amber-50 p-3">
            <p className="flex items-center gap-2 text-xs font-semibold text-amber-800">
              <ShieldCheck size={14} />
              Human review required
            </p>
            <p className="mt-1 text-[11px] leading-relaxed text-amber-800">
              Green, Amber and Red are indicative review categories only.
              The AI does not make the final lending decision. The demo policy
              and customer data are synthetic and are not regulatory standards.
            </p>
          </div>

          <form onSubmit={handleReview} className="mt-5 border-t border-slate-200 pt-5">
            <h4 className="text-xs font-semibold text-[#102A43]">
              Record human review
            </h4>

            <label className="mt-3 block text-[11px] font-medium text-slate-600">
              Reviewer
            </label>
            <input
              value={reviewer}
              onChange={(event) => setReviewer(event.target.value)}
              required
              minLength={2}
              maxLength={120}
              className="mt-1 w-full rounded-lg border border-slate-200 px-3 py-2 text-xs outline-none focus:border-[#0070AD]"
            />

            <label className="mt-3 block text-[11px] font-medium text-slate-600">
              Human decision
            </label>
            <select
              value={decision}
              onChange={(event) => setDecision(event.target.value as typeof decision)}
              className="mt-1 w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-[#0070AD]"
            >
              <option value="defer">Defer decision</option>
              <option value="request_information">Request information</option>
              <option value="approve">Approve</option>
              <option value="reject">Reject</option>
            </select>

            <label className="mt-3 block text-[11px] font-medium text-slate-600">
              Review comments
            </label>
            <textarea
              value={comments}
              onChange={(event) => setComments(event.target.value)}
              rows={3}
              maxLength={4000}
              placeholder="Add the rationale or any follow-up requirements..."
              className="mt-1 w-full resize-y rounded-lg border border-slate-200 px-3 py-2 text-xs outline-none focus:border-[#0070AD]"
            />

            <button
              type="submit"
              disabled={savingReview || reviewer.trim().length < 2}
              className="mt-3 flex items-center justify-center gap-2 rounded-lg border border-[#0070AD] px-4 py-2.5 text-xs font-semibold text-[#0070AD] hover:bg-sky-50 disabled:opacity-50"
            >
              {savingReview ? <LoaderCircle size={14} className="animate-spin" /> : <CheckCircle2 size={14} />}
              Save human review
            </button>

            {reviewMessage && (
              <p role="status" className="mt-2 text-xs text-emerald-700">
                {reviewMessage}
              </p>
            )}
          </form>

          {assessment.reviews && assessment.reviews.length > 0 && (
            <div className="mt-5 border-t border-slate-200 pt-4">
              <h4 className="text-xs font-semibold text-[#102A43]">
                Previous human reviews
              </h4>
              <ul className="mt-2 space-y-2">
                {assessment.reviews.map((review) => (
                  <li key={review.review_id} className="rounded-lg bg-slate-50 p-3 text-[11px]">
                    <p className="font-semibold text-slate-700">
                      {review.reviewer_name} · {decisionLabels[review.decision] ?? review.decision}
                    </p>
                    {review.comments && (
                      <p className="mt-1 text-slate-600">{review.comments}</p>
                    )}
                    <p className="mt-1 text-slate-400">
                      {review.created_at ? new Date(review.created_at).toLocaleString() : ''}
                    </p>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </>
      )}
    </section>
  )
}
