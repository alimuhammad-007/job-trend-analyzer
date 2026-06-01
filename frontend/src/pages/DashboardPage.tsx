/**
 * src/pages/DashboardPage.tsx
 */

import { useQuery } from '@tanstack/react-query'
import { Briefcase, TrendingUp, Globe, Building2, Zap, BarChart3 } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import { motion } from 'framer-motion'
import { fetchDashboardStats, fetchTopSkills, fetchJobs } from '@/lib/api'
import StatCard    from '@/components/shared/StatCard'
import PageHeader from '@/components/shared/PageHeader'
import EmptyState from '@/components/shared/EmptyState'
import {
  formatNumber, formatSalary, formatPct,
  timeAgo, countryFlag, CHART_COLORS,
  CHART_AXIS_COLOR,
} from '@/lib/utils'

function SkillTooltip({ active, payload }: any) {
  if (!active || !payload?.length) return null
  const d = payload[0].payload
  return (
    <div className="bg-card border border-border rounded-lg px-3 py-2 text-xs shadow-xl">
      <p className="font-medium text-foreground mb-1">{d.name}</p>
      <p className="text-muted-foreground">{formatNumber(d.job_count)} jobs</p>
      {d.pct && <p className="text-muted-foreground">{d.pct}% of listings</p>}
    </div>
  )
}

export default function DashboardPage() {
  const statsQuery = useQuery({ queryKey: ['dashboard-stats'], queryFn: fetchDashboardStats, staleTime: 1000 * 60 * 10 })
  const skillsQuery = useQuery({ queryKey: ['top-skills'], queryFn: () => fetchTopSkills() })
  const jobsQuery = useQuery({ queryKey: ['recent-jobs'], queryFn: () => fetchJobs() })

  const stats = statsQuery.data
  // SAFELY handle skills: agar data array nahi hai toh empty array use karo
  const skills = Array.isArray(skillsQuery.data) ? skillsQuery.data : []
  const jobs   = jobsQuery.data?.items ?? []
  const loading = statsQuery.isLoading

  return (
    <div className="space-y-6">
      <PageHeader title="Market Overview" subtitle="Real-time job market intelligence" />

      {/* KPI Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard loading={loading} label="Total Jobs" value={formatNumber(stats?.total_jobs)} icon={Briefcase} change={stats?.hiring_growth_pct} subtext={`${formatNumber(stats?.jobs_last_30_days)} this month`} />
        <StatCard loading={loading} label="Companies Hiring" value={formatNumber(stats?.total_companies)} icon={Building2} subtext="Active employers" />
        <StatCard loading={loading} label="Remote Roles" value={formatPct(stats?.remote_pct)} icon={Globe} subtext="Of all listings" />
        <StatCard loading={loading} label="Skills Tracked" value={formatNumber(stats?.total_skills_tracked)} icon={Zap} subtext="Across all postings" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-5 gap-4">
        {/* Top skills chart */}
        <div className="lg:col-span-3 rounded-xl border border-border bg-card p-5">
          <h3 className="text-sm font-semibold mb-4">Top Skills in Demand</h3>
          {skillsQuery.isLoading ? <div className="h-64 skeleton" /> : skills.length === 0 ? (
            <EmptyState icon={BarChart3} title="No skill data" />
          ) : (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={skills} layout="vertical" margin={{ left: 4, right: 20 }}>
                <XAxis type="number" hide />
                <YAxis type="category" dataKey="name" width={90} tick={{ fontSize: 11, fill: CHART_AXIS_COLOR }} />
                <Tooltip content={<SkillTooltip />} />
                <Bar dataKey="job_count" radius={[0, 4, 4, 0]}>
                  {skills.map((_, i) => (
                    <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>

        {/* Top companies */}
        <div className="lg:col-span-2 rounded-xl border border-border bg-card p-5">
          <h3 className="text-sm font-semibold mb-4">Top Hiring Companies</h3>
          {(stats?.top_companies ?? []).slice(0, 8).map((co) => (
            <div key={co.id} className="flex items-center gap-3 p-2 border-b last:border-0">
              <div className="w-8 h-8 rounded bg-primary/10 flex items-center justify-center text-xs font-bold">{co.name.slice(0, 2).toUpperCase()}</div>
              <div className="flex-1 text-xs">{co.name} - {formatNumber(co.job_count)} jobs</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}