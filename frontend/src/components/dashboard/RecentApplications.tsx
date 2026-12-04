import {
  ArrowRight,
  ChevronDown,
  Search,
} from 'lucide-react'
import { useMemo, useState } from 'react'
import type { LoanApplication } from '../../types/dashboard'

interface RecentApplicationsProps {
  applications: LoanApplication[]
  onSelect: (application: LoanApplication) => void
}

const statusStyles = {
  'Under Review': 'bg-blue-50 text-blue-700',
  'Documents Required': 'bg-orange-50 text-orange-700',
  'Ready for Decision': 'bg-cyan-50 text-cyan-700',
  Completed: 'bg-emerald-50 text-emerald-700',
}

const riskStyles = {
  Unassessed: 'bg-slate-100 text-slate-600',
  Low: 'bg-emerald-50 text-emerald-700',
  Medium: 'bg-amber-50 text-amber-700',
  High: 'bg-red-50 text-red-700',
}

export default function RecentApplications({
  applications,
  onSelect,
}: RecentApplicationsProps) {
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('All')

  const filteredApplications = useMemo(() => {
    return applications.filter((application) => {
      const matchesSearch = [
        application.applicant,
        application.id,
        application.loanType,
      ]
        .join(' ')
        .toLowerCase()
        .includes(search.toLowerCase())

      const matchesStatus =
        statusFilter === 'All' || application.status === statusFilter

      return matchesSearch && matchesStatus
    })
  }, [applications, search, statusFilter])

  return (
    <section className="overflow-hidden rounded-xl border border-slate-200/80 bg-white shadow-sm">
      <div className="flex flex-col justify-between gap-4 border-b border-slate-100 p-5 sm:flex-row sm:items-center">
        <div>
          <h2 className="text-sm font-semibold text-[#102A43]">
            Recent Applications
          </h2>
          <p className="mt-1 text-[11px] text-slate-400">
            Monitor and review incoming loan applications
          </p>
        </div>

        <button className="flex items-center gap-2 text-xs font-semibold text-[#0070AD] transition hover:text-[#12ABDB]">
          View all applications
          <ArrowRight size={14} />
        </button>
      </div>

      <div className="flex flex-col gap-3 border-b border-slate-100 p-4 sm:flex-row">
        <div className="flex h-9 flex-1 items-center gap-2 rounded-lg border border-slate-200 px-3">
          <Search size={15} className="text-slate-400" />
          <input
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search applicant or reference..."
            className="w-full bg-transparent text-xs outline-none placeholder:text-slate-400"
          />
        </div>

        <div className="relative">
          <select
            value={statusFilter}
            onChange={(event) => setStatusFilter(event.target.value)}
            className="h-9 w-full appearance-none rounded-lg border border-slate-200 bg-white py-0 pl-3 pr-9 text-xs text-slate-600 outline-none sm:w-48"
          >
            <option value="All">All statuses</option>
            <option value="Under Review">Under Review</option>
            <option value="Documents Required">Documents Required</option>
            <option value="Ready for Decision">Ready for Decision</option>
            <option value="Completed">Completed</option>
          </select>
          <ChevronDown
            size={14}
            className="pointer-events-none absolute right-3 top-3 text-slate-400"
          />
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full min-w-[850px] text-left">
          <thead>
            <tr className="bg-slate-50/70 text-[10px] font-semibold uppercase tracking-wider text-slate-400">
              <th className="px-5 py-3">Applicant</th>
              <th className="px-4 py-3">Loan type</th>
              <th className="px-4 py-3">Requested amount</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">Risk</th>
              <th className="px-4 py-3">Submitted</th>
              <th className="px-4 py-3">Progress</th>
            </tr>
          </thead>

          <tbody className="divide-y divide-slate-100">
            {filteredApplications.map((application) => (
              <tr
                key={application.id}
                onClick={() => onSelect(application)}
                className="cursor-pointer transition hover:bg-blue-50/40"
              >
                <td className="px-5 py-4">
                  <div className="font-medium text-xs text-[#102A43]">
                    {application.applicant}
                  </div>
                  <div className="mt-1 text-[10px] text-slate-400">
                    {application.id}
                  </div>
                </td>

                <td className="px-4 py-4 text-xs text-slate-600">
                  {application.loanType}
                </td>

                <td className="px-4 py-4 text-xs font-semibold text-[#102A43]">
                  {new Intl.NumberFormat('en-IE', {
                    style: 'currency',
                    currency: application.currency,
                    maximumFractionDigits: 0,
                  }).format(application.requestedAmount)}
                </td>

                <td className="px-4 py-4">
                  <span className={`whitespace-nowrap rounded-md px-2.5 py-1.5 text-[10px] font-medium ${statusStyles[application.status]}`}>
                    {application.status}
                  </span>
                </td>

                <td className="px-4 py-4">
                  <span className={`rounded-md px-2.5 py-1.5 text-[10px] font-medium ${riskStyles[application.riskLevel]}`}>
                    {application.riskLevel}
                  </span>
                </td>

                <td className="whitespace-nowrap px-4 py-4 text-[11px] text-slate-500">
                  {application.submittedAt}
                </td>

                <td className="px-4 py-4">
                  <div className="flex items-center gap-2">
                    <div className="h-1.5 w-16 overflow-hidden rounded-full bg-slate-100">
                      <div
                        className="h-full rounded-full bg-[#12ABDB]"
                        style={{ width: `${application.progress}%` }}
                      />
                    </div>
                    <span className="text-[10px] text-slate-500">
                      {application.progress}%
                    </span>
                  </div>
                </td>
              </tr>
            ))}

            {filteredApplications.length === 0 && (
              <tr>
                <td colSpan={7} className="py-12 text-center text-xs text-slate-400">
                  No applications match your search.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      <div className="border-t border-slate-100 px-5 py-3 text-[10px] text-slate-400">
        Showing {filteredApplications.length} of {applications.length} applications
      </div>
    </section>
  )
}
