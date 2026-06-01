import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Search, Filter } from 'lucide-react'
import { fetchJobs } from '@/lib/api'
import PageHeader from '@/components/shared/PageHeader'
import EmptyState from '@/components/shared/EmptyState'
import SkillBadge from '@/components/shared/SkillBadge'
import { formatSalary, timeAgo, countryFlag } from '@/lib/utils'

export default function JobsPage() {
  const [search, setSearch]   = useState('')
  const [country, setCountry] = useState('')
  const [remote, setRemote]   = useState<boolean | undefined>()
  const [page, setPage]       = useState(1)

  const { data, isLoading } = useQuery({
    queryKey: ['jobs', { search, country, is_remote: remote, page }],
    queryFn: () => fetchJobs({ search: search || undefined, country: country || undefined, is_remote: remote, page, page_size: 20 }),
  })

  return (
    <div className="space-y-6">
      <PageHeader title="Job Listings" subtitle={`${data?.total ?? 0} listings collected`} />

      {/* Filters */}
      <div className="flex flex-wrap gap-3">
        <div className="relative flex items-center">
          <Search className="absolute left-2.5 w-3.5 h-3.5 text-muted-foreground" />
          <input value={search} onChange={(e) => { setSearch(e.target.value); setPage(1) }}
            placeholder="Search title, company…"
            className="h-9 pl-8 pr-3 text-sm bg-card border border-border rounded-md focus:outline-none focus:ring-1 focus:ring-primary/50 w-52" />
        </div>
        <select value={country} onChange={(e) => { setCountry(e.target.value); setPage(1) }}
          className="h-9 px-3 text-sm bg-card border border-border rounded-md focus:outline-none text-foreground">
          <option value="">All countries</option>
          {['us','gb','ca','au','de','in','sg','remote'].map((c) => <option key={c} value={c}>{c.toUpperCase()}</option>)}
        </select>
        <button onClick={() => setRemote(remote === true ? undefined : true)}
          className={`h-9 px-3 text-xs rounded-md border transition-colors ${remote ? 'bg-primary/10 text-primary border-primary/30' : 'bg-card text-muted-foreground border-border hover:bg-muted/50'}`}>
          Remote only
        </button>
      </div>

      {/* Table */}
      <div className="rounded-xl border border-border bg-card overflow-hidden">
        {isLoading ? (
          <div className="p-6 space-y-3">{Array.from({ length: 8 }).map((_, i) => <div key={i} className="skeleton h-14 rounded-lg" />)}</div>
        ) : !data?.items.length ? (
          <EmptyState icon={Search} title="No jobs found" message="Try adjusting your filters or collect new data." />
        ) : (
          <>
            <table className="w-full text-sm">
              <thead className="border-b border-border">
                <tr className="text-left">
                  <th className="px-5 py-3 text-xs font-medium text-muted-foreground">Title</th>
                  <th className="px-3 py-3 text-xs font-medium text-muted-foreground hidden md:table-cell">Company</th>
                  <th className="px-3 py-3 text-xs font-medium text-muted-foreground hidden lg:table-cell">Skills</th>
                  <th className="px-3 py-3 text-xs font-medium text-muted-foreground">Salary</th>
                  <th className="px-3 py-3 text-xs font-medium text-muted-foreground hidden sm:table-cell">Posted</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {data.items.map((job) => (
                  <tr key={job.id} className="hover:bg-muted/30 transition-colors">
                    <td className="px-5 py-3">
                      <p className="font-medium text-foreground">{job.title}</p>
                      <div className="flex items-center gap-1 mt-0.5">
                        <span className="text-xs text-muted-foreground">{countryFlag(job.country)}</span>
                        {job.is_remote && <span className="text-xs text-emerald-400">Remote</span>}
                      </div>
                    </td>
                    <td className="px-3 py-3 hidden md:table-cell"><span className="text-xs text-muted-foreground">{job.company ?? '—'}</span></td>
                    <td className="px-3 py-3 hidden lg:table-cell">
                      <div className="flex flex-wrap gap-1">{job.skills.slice(0, 3).map((s) => <SkillBadge key={s} name={s} size="sm" />)}</div>
                    </td>
                    <td className="px-3 py-3 text-xs font-medium text-foreground tabular-nums">
                      {job.salary_min ? formatSalary(job.salary_min, true) : '—'}
                    </td>
                    <td className="px-3 py-3 hidden sm:table-cell text-xs text-muted-foreground">{timeAgo(job.date_posted)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {/* Pagination */}
            <div className="flex items-center justify-between px-5 py-3 border-t border-border">
              <span className="text-xs text-muted-foreground">Page {data.page} of {data.total_pages}</span>
              <div className="flex gap-2">
                <button disabled={page <= 1} onClick={() => setPage(p => p - 1)} className="px-3 py-1.5 text-xs rounded-md border border-border disabled:opacity-40 hover:bg-muted/50 transition-colors">Prev</button>
                <button disabled={page >= data.total_pages} onClick={() => setPage(p => p + 1)} className="px-3 py-1.5 text-xs rounded-md border border-border disabled:opacity-40 hover:bg-muted/50 transition-colors">Next</button>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  )
}
