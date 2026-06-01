import { useQuery } from '@tanstack/react-query'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import { fetchSalaryBySkill, fetchSalaryByCountry, fetchSalaryDistribution } from '@/lib/api'
import PageHeader from '@/components/shared/PageHeader'
import { formatSalary, CHART_COLORS, CHART_AXIS_COLOR } from '@/lib/utils'

export default function SalaryPage() {
  const { data: bySkill = [] }   = useQuery({ queryKey: ['salary-skill'], queryFn: () => fetchSalaryBySkill({ limit: 15 }) })
  const { data: byCountry = [] } = useQuery({ queryKey: ['salary-country'], queryFn: fetchSalaryByCountry })
  const { data: dist }           = useQuery({ queryKey: ['salary-dist'], queryFn: fetchSalaryDistribution })

  const distData = dist ? dist.buckets.map((b, i) => ({ bucket: b, count: dist.counts[i] })) : []

  return (
    <div className="space-y-6">
      <PageHeader title="Salary Intelligence" subtitle="Compensation data across skills, companies, and countries" />
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="rounded-xl border border-border bg-card p-5">
          <h3 className="text-sm font-semibold text-foreground mb-4">Highest Paying Skills (USD)</h3>
          <ResponsiveContainer width="100%" height={320}>
            <BarChart data={bySkill} layout="vertical">
              <XAxis type="number" tick={{ fontSize: 10, fill: CHART_AXIS_COLOR }} tickFormatter={(v) => formatSalary(v, true)} tickLine={false} axisLine={false} />
              <YAxis type="category" dataKey="skill" width={110} tick={{ fontSize: 10, fill: CHART_AXIS_COLOR }} tickLine={false} axisLine={false} />
              <Tooltip formatter={(v: any) => [formatSalary(v), 'Avg Salary']} contentStyle={{ background: 'hsl(var(--card))', border: '1px solid hsl(var(--border))', borderRadius: 8 }} />
              <Bar dataKey="avg_salary" radius={[0, 4, 4, 0]}>
                {bySkill.map((_, i) => <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="space-y-4">
          <div className="rounded-xl border border-border bg-card p-5">
            <h3 className="text-sm font-semibold text-foreground mb-4">Salary Distribution</h3>
            <ResponsiveContainer width="100%" height={160}>
              <BarChart data={distData}>
                <XAxis dataKey="bucket" tick={{ fontSize: 9, fill: CHART_AXIS_COLOR }} tickLine={false} axisLine={false} />
                <YAxis tick={{ fontSize: 9, fill: CHART_AXIS_COLOR }} tickLine={false} axisLine={false} />
                <Tooltip contentStyle={{ background: 'hsl(var(--card))', border: '1px solid hsl(var(--border))', borderRadius: 8 }} />
                <Bar dataKey="count" fill={CHART_COLORS[0]} radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="rounded-xl border border-border bg-card p-5">
            <h3 className="text-sm font-semibold text-foreground mb-3">By Country</h3>
            <div className="space-y-2">
              {byCountry.slice(0, 6).map((c, i) => (
                <div key={c.country} className="flex items-center gap-3">
                  <span className="text-xs text-muted-foreground w-8 uppercase">{c.country}</span>
                  <div className="flex-1 h-2 bg-muted rounded-full overflow-hidden">
                    <div className="h-full rounded-full" style={{ width: `${(c.avg_salary / (byCountry[0]?.avg_salary || 1)) * 100}%`, background: CHART_COLORS[i % CHART_COLORS.length] }} />
                  </div>
                  <span className="text-xs font-medium text-foreground tabular-nums w-16 text-right">{formatSalary(c.avg_salary, true)}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
