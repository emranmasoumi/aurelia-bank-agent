import { useState } from 'react'
import {
  ArrowUpRight,
  CalendarDays,
  LoaderCircle,
  RefreshCw,
} from 'lucide-react'

import Sidebar from './components/layout/Sidebar'
import Topbar from './components/layout/Topbar'

import StatCards from './components/dashboard/StatCards'
import LoanStatusChart from './components/dashboard/LoanStatusChart'
import RecentApplications from './components/dashboard/RecentApplications'
import AssessmentPanel from './components/dashboard/AssessmentPanel'

import { useDashboard } from './hooks/useDashboard'
import type { LoanApplication } from './types/dashboard'

function App() {
  const [activeItem, setActiveItem] = useState('Dashboard')
  const [selectedApplication, setSelectedApplication] =
    useState<LoanApplication | null>(null)

  const { data, loading, error, reload } = useDashboard()

  const pageDescriptions: Record<string, string> = {
    Dashboard: 'Loan portfolio overview',
    Applications: 'Review and manage loan applications',
    'AI Assessments': 'Review AI-generated loan assessments',
    'Credit Policy': 'Bank credit policy and knowledge base',
  }

  return (
    <div className="min-h-screen bg-[#F4F7FB]">
      <Sidebar
        activeItem={activeItem}
        onNavigate={setActiveItem}
      />

      <div className="min-h-screen md:ml-[240px]">
        <Topbar
          title={activeItem}
          subtitle={pageDescriptions[activeItem]}
        />

        <main className="mx-auto max-w-[1600px] space-y-6 p-5 md:p-8">
          {activeItem === 'Dashboard' ? (
            <>
              <section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
                <div>
                  <h1 className="text-[25px] font-semibold tracking-tight text-[#102A43]">
                    Loan portfolio overview
                  </h1>
                  <p className="mt-1 text-xs text-slate-500">
                    Current application volume and review status.
                  </p>
                </div>

                <div className="flex h-9 items-center gap-2 rounded-lg border border-slate-200 bg-white px-3 text-xs text-slate-500">
                  <CalendarDays size={14} />
                  {new Intl.DateTimeFormat('en-GB', {
                    day: 'numeric',
                    month: 'long',
                    year: 'numeric',
                  }).format(new Date())}
                </div>
              </section>

              {loading && !data ? (
                <section
                  aria-live="polite"
                  className="flex min-h-[320px] flex-col items-center justify-center rounded-xl border border-slate-200 bg-white p-8 text-center shadow-sm"
                >
                  <LoaderCircle
                    size={32}
                    className="animate-spin text-[#0070AD]"
                  />
                  <h2 className="mt-4 text-sm font-semibold text-[#102A43]">
                    Loading your dashboard
                  </h2>
                  <p className="mt-1 text-xs text-slate-500">
                    Connecting to Aurelia services...
                  </p>
                </section>
              ) : error && !data ? (
                <section
                  role="alert"
                  className="flex min-h-[320px] flex-col items-center justify-center rounded-xl border border-red-100 bg-white p-8 text-center shadow-sm"
                >
                  <div className="flex h-12 w-12 items-center justify-center rounded-full bg-red-50 text-red-500">
                    <RefreshCw size={22} />
                  </div>

                  <h2 className="mt-4 text-base font-semibold text-[#102A43]">
                    Unable to load dashboard
                  </h2>

                  <p className="mt-2 max-w-md text-sm text-slate-500">
                    {error}
                  </p>

                  <button
                    onClick={reload}
                    className="mt-5 flex h-10 items-center gap-2 rounded-lg bg-[#0070AD] px-4 text-xs font-semibold text-white transition hover:bg-[#005D91]"
                  >
                    <RefreshCw size={14} />
                    Try again
                  </button>
                </section>
              ) : data ? (
                <>
                  {error && (
                    <div
                      role="status"
                      className="flex items-center justify-between gap-3 rounded-lg border border-amber-200 bg-amber-50 px-4 py-3"
                    >
                      <p className="text-xs text-amber-800">
                        Refresh failed. Showing the last successfully loaded data.
                      </p>
                      <button
                        onClick={reload}
                        className="shrink-0 text-xs font-semibold text-amber-900 underline"
                      >
                        Retry
                      </button>
                    </div>
                  )}

                  <StatCards stats={data.stats} />

                  <LoanStatusChart
                    segments={data.loanStatusSegments}
                  />

                  <RecentApplications
                    applications={data.recentApplications}
                    onSelect={setSelectedApplication}
                  />
                </>
              ) : null}

              <div className="flex flex-col justify-between gap-2 border-t border-slate-200 pt-4 text-[10px] text-slate-400 sm:flex-row">
                <span>
                  © 2026 Aurelia Bank Agent. All rights reserved.
                </span>
                <span className="flex items-center gap-1">
                  Powered by AI-assisted workflows
                  <ArrowUpRight size={12} />
                </span>
              </div>
            </>
          ) : activeItem === 'Applications' ? (
            <section className="space-y-5">
              <div>
                <h2 className="text-xl font-semibold text-[#102A43]">
                  Loan applications
                </h2>
                <p className="mt-1 text-sm text-slate-500">
                  Applications retrieved from the Aurelia database.
                </p>
              </div>

              {loading && !data ? (
                <div className="rounded-xl border border-slate-200 bg-white p-8 text-sm text-slate-500">
                  Loading applications...
                </div>
              ) : error && !data ? (
                <div role="alert" className="rounded-xl border border-red-100 bg-white p-8">
                  <p className="text-sm text-red-600">{error}</p>
                  <button
                    onClick={reload}
                    className="mt-3 text-xs font-semibold text-[#0070AD] underline"
                  >
                    Try again
                  </button>
                </div>
              ) : data ? (
                <RecentApplications
                  applications={data.recentApplications}
                  onSelect={setSelectedApplication}
                />
              ) : null}
            </section>
          ) : (
            <section className="rounded-xl border border-slate-200 bg-white p-8 shadow-sm">
              <h2 className="text-xl font-semibold text-[#102A43]">
                {activeItem}
              </h2>
              <p className="mt-2 text-sm text-slate-500">
                {activeItem === 'AI Assessments'
                  ? 'AI-generated assessments and human review will appear here.'
                  : 'The bank credit policy and its searchable knowledge base will appear here.'}
              </p>
              <button
                onClick={() => setActiveItem('Dashboard')}
                className="mt-5 rounded-lg bg-[#0070AD] px-4 py-2 text-xs font-medium text-white hover:bg-[#005D91]"
              >
                Return to Dashboard
              </button>
            </section>
          )}
        </main>
      </div>

      {selectedApplication && (
        <div
          className="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-[#102A43]/40 p-4 backdrop-blur-sm sm:items-center"
          onClick={() => setSelectedApplication(null)}
        >
          <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="application-dialog-title"
            className="my-auto max-h-[calc(100vh-2rem)] w-full max-w-2xl overflow-y-auto overscroll-contain rounded-2xl bg-white p-6 shadow-2xl"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="flex items-start justify-between">
              <div>
                <span className="text-[10px] font-semibold uppercase tracking-wider text-[#0070AD]">
                  Loan application
                </span>
                <h2
                  id="application-dialog-title"
                  className="mt-2 text-lg font-semibold text-[#102A43]"
                >
                  {selectedApplication.applicant}
                </h2>
                <p className="mt-1 text-xs text-slate-400">
                  {selectedApplication.id}
                </p>
              </div>

              <button
                aria-label="Close"
                onClick={() => setSelectedApplication(null)}
                className="rounded-lg px-2 py-1 text-slate-400 hover:bg-slate-100"
              >
                ✕
              </button>
            </div>

            <div className="mt-6 grid grid-cols-2 gap-4">
              <div className="rounded-lg bg-slate-50 p-4">
                <span className="text-[10px] text-slate-400">Loan type</span>
                <p className="mt-1 text-sm font-medium text-slate-700">
                  {selectedApplication.loanType}
                </p>
              </div>

              <div className="rounded-lg bg-slate-50 p-4">
                <span className="text-[10px] text-slate-400">Requested amount</span>
                <p className="mt-1 text-sm font-medium text-slate-700">
                  {new Intl.NumberFormat('en-IE', {
                    style: 'currency',
                    currency: selectedApplication.currency,
                    maximumFractionDigits: 0,
                  }).format(selectedApplication.requestedAmount)}
                </p>
              </div>

              <div className="rounded-lg bg-slate-50 p-4">
                <span className="text-[10px] text-slate-400">Status</span>
                <p className="mt-1 text-sm font-medium text-slate-700">
                  {selectedApplication.status}
                </p>
              </div>

              <div className="rounded-lg bg-slate-50 p-4">
                <span className="text-[10px] text-slate-400">Risk assessment</span>
                <p className="mt-1 text-sm font-medium text-slate-700">
                  {selectedApplication.riskLevel}
                </p>
              </div>
            </div>

            <AssessmentPanel applicationId={selectedApplication.id} />

            <p className="mt-5 text-[10px] leading-relaxed text-slate-400">
              Synthetic demonstration environment. AI risk categories are
              indicative only and do not replace a human lending decision.
            </p>

            <button
              onClick={() => setSelectedApplication(null)}
              className="mt-5 w-full rounded-lg bg-[#0070AD] py-3 text-xs font-semibold text-white hover:bg-[#005D91]"
            >
              Close details
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

export default App
