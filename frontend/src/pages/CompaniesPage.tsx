import { useQuery } from '@tanstack/react-query'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import { fetchCompanies } from '@/lib/api'
import PageHeader from '@/components/shared/PageHeader'
import { formatNumber, formatSalary, countryFlag, timeAgo, CHART_COLORS, CHART_AXIS_COLOR } from '@/lib/utils'

export default function CompaniesPage() {
  const { data: companies = [], isLoading } = useQuery({ queryKey: ['companies'], queryFn: () => fetchCompanies({ limit: 30 }) })

  return (
    <div className="space-y-6">
      <PageHeader title="Company Insights" subtitle="Which companies are hiring the most" />
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-4">
        <div className="lg:col-span-3 rounded-xl border border-border bg-card">
          <div className="p-5 border-b border-border"><h3 className="text-sm font-semibold">All Companies</h3></div>
          <div className="divide-y divide-border">
            {companies.map((co, i) => (
              <div key={co.id} className="flex items-center gap-4 px-5 py-3 hover:bg-muted/30 transition-colors">
                <span className="text-xs text-muted-foreground w-5 tabular-nums">{i + 1}</span>
                <div className="w-8 h-8 rounded-md bg-primary/10 flex items-center justify-center text-xs font-semibold text-primary flex-shrink-0">
                  {co.name.slice(0, 2).toUpperCase()}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-foreground truncate">{co.name}</p>
                  <p className="text-xs text-muted-foreground">{countryFlag(co.country)} {co.country?.toUpperCase()}</p>
                </div>
                <span className="text-xs font-medium text-foreground">{formatNumber(co.job_count)} jobs</span>
                {co.avg_salary && <span className="text-xs text-muted-foreground">{formatSalary(co.avg_salary, true)}</span>}
              </div>
            ))}
          </div>
        </div>
        <div className="lg:col-span-2 rounded-xl border border-border bg-card p-5">
          <h3 className="text-sm font-semibold text-foreground mb-4">Top 15 by Job Count</h3>
          <ResponsiveContainer width="100%" height={400}>
            <BarChart data={companies.slice(0, 15)} layout="vertical">
              <XAxis type="number" tick={{ fontSize: 9, fill: CHART_AXIS_COLOR }} tickLine={false} axisLine={false} />
              <YAxis type="category" dataKey="name" width={100} tick={{ fontSize: 9, fill: CHART_AXIS_COLOR }} tickLine={false} axisLine={false} />
              <Tooltip formatter={(v: any) => [formatNumber(v), 'Jobs']} contentStyle={{ background: 'hsl(var(--card))', border: '1px solid hsl(var(--border))', borderRadius: 8 }} />
              <Bar dataKey="job_count" radius={[0, 4, 4, 0]}>
                {companies.slice(0, 15).map((_, i) => <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  )
}
