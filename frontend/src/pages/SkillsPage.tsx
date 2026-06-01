import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, PieChart, Pie, Legend } from 'recharts'
import { Zap } from 'lucide-react'
import { fetchSkills, fetchSkillsByCategory } from '@/lib/api'
import PageHeader from '@/components/shared/PageHeader'
import SkillBadge from '@/components/shared/SkillBadge'
import { formatNumber, CHART_COLORS, CHART_AXIS_COLOR } from '@/lib/utils'

export default function SkillsPage() {
  const [limit, setLimit] = useState(25)
  const { data: skills = [], isLoading } = useQuery({ queryKey: ['skills', limit], queryFn: () => fetchSkills({ limit }) })
  const { data: byCategory = {} } = useQuery({ queryKey: ['skills-by-category'], queryFn: fetchSkillsByCategory })

  const categoryData = Object.entries(byCategory).map(([cat, items]) => ({
    name: cat, value: (items as any[]).reduce((s, i) => s + i.job_count, 0)
  }))

  return (
    <div className="space-y-6">
      <PageHeader title="Skill Demand Analytics" subtitle="Which skills appear most in job listings" />
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2 rounded-xl border border-border bg-card p-5">
          <h3 className="text-sm font-semibold text-foreground mb-4">Top {limit} Skills</h3>
          {isLoading ? <div className="h-64 skeleton rounded" /> : (
            <ResponsiveContainer width="100%" height={400}>
              <BarChart data={skills} layout="vertical">
                <XAxis type="number" tick={{ fontSize: 10, fill: CHART_AXIS_COLOR }} tickLine={false} axisLine={false} />
                <YAxis type="category" dataKey="name" width={110} tick={{ fontSize: 10, fill: CHART_AXIS_COLOR }} tickLine={false} axisLine={false} />
                <Tooltip formatter={(v: any) => [formatNumber(v), 'Jobs']} contentStyle={{ background: 'hsl(var(--card))', border: '1px solid hsl(var(--border))', borderRadius: 8 }} />
                <Bar dataKey="job_count" radius={[0, 4, 4, 0]}>
                  {skills.map((_, i) => <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />)}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>
        <div className="rounded-xl border border-border bg-card p-5">
          <h3 className="text-sm font-semibold text-foreground mb-4">By Category</h3>
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie data={categoryData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80} label={({ name }) => name}>
                {categoryData.map((_, i) => <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />)}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
          <div className="mt-4 flex flex-wrap gap-1.5">
            {skills.slice(0, 20).map((s) => <SkillBadge key={s.name} name={s.name} category={s.category ?? ''} />)}
          </div>
        </div>
      </div>
    </div>
  )
}
