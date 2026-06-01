import { useQuery } from '@tanstack/react-query'
import { PieChart, Pie, Cell, Tooltip, BarChart, Bar, XAxis, YAxis, ResponsiveContainer } from 'recharts'
import { fetchCountryStats, fetchRemoteVsOnsite } from '@/lib/api'
import PageHeader from '@/components/shared/PageHeader'
import { formatNumber, formatPct, countryFlag, CHART_COLORS, CHART_AXIS_COLOR } from '@/lib/utils'

export default function GeographicPage() {
  const { data: countries = [] } = useQuery({ queryKey: ['countries'], queryFn: fetchCountryStats })
  const { data: remote }         = useQuery({ queryKey: ['remote-onsite'], queryFn: fetchRemoteVsOnsite })

  const pieData = remote ? [
    { name: 'Remote', value: remote.remote },
    { name: 'On-site', value: remote.onsite },
  ] : []

  return (
    <div className="space-y-6">
      <PageHeader title="Geographic Insights" subtitle="Where jobs are located and remote work distribution" />
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="rounded-xl border border-border bg-card p-5">
          <h3 className="text-sm font-semibold text-foreground mb-2">Remote vs On-site</h3>
          {remote && (
            <>
              <div className="flex items-center justify-center gap-6 mb-2">
                <div className="text-center"><p className="text-2xl font-bold text-foreground">{formatPct(remote.remote_pct)}</p><p className="text-xs text-muted-foreground">Remote</p></div>
                <div className="text-center"><p className="text-2xl font-bold text-muted-foreground">{formatPct(100 - remote.remote_pct)}</p><p className="text-xs text-muted-foreground">On-site</p></div>
              </div>
              <ResponsiveContainer width="100%" height={160}>
                <PieChart><Pie data={pieData} dataKey="value" cx="50%" cy="50%" outerRadius={60} label={({ name }) => name}>
                  {pieData.map((_, i) => <Cell key={i} fill={CHART_COLORS[i]} />)}
                </Pie><Tooltip /></PieChart>
              </ResponsiveContainer>
            </>
          )}
        </div>
        <div className="lg:col-span-2 rounded-xl border border-border bg-card p-5">
          <h3 className="text-sm font-semibold text-foreground mb-4">Jobs by Country</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={countries.slice(0, 12)}>
              <XAxis dataKey="country" tick={{ fontSize: 10, fill: CHART_AXIS_COLOR }} tickFormatter={(v) => v.toUpperCase()} tickLine={false} axisLine={false} />
              <YAxis tick={{ fontSize: 10, fill: CHART_AXIS_COLOR }} tickLine={false} axisLine={false} />
              <Tooltip formatter={(v: any) => [formatNumber(v), 'Jobs']} contentStyle={{ background: 'hsl(var(--card))', border: '1px solid hsl(var(--border))', borderRadius: 8 }} />
              <Bar dataKey="job_count" radius={[4, 4, 0, 0]}>
                {countries.slice(0, 12).map((_, i) => <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
      <div className="rounded-xl border border-border bg-card">
        <div className="p-5 border-b border-border"><h3 className="text-sm font-semibold">Country Breakdown</h3></div>
        <div className="divide-y divide-border">
          {countries.map((c, i) => (
            <div key={c.country} className="flex items-center gap-4 px-5 py-3">
              <span className="text-lg">{countryFlag(c.country)}</span>
              <div className="flex-1"><p className="text-sm font-medium text-foreground">{c.country.toUpperCase()}</p></div>
              <span className="text-xs text-muted-foreground">{formatNumber(c.job_count)} jobs</span>
              <span className="text-xs text-emerald-400">{formatNumber(c.remote_count)} remote</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
