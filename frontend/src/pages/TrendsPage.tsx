/**
 * src/pages/TrendsPage.tsx
 * ─────────────────────────
 * Shows skill demand over time.
 */
import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { 
  LineChart, Line, XAxis, YAxis, Tooltip, 
  ResponsiveContainer, Legend, CartesianGrid 
} from 'recharts';
import { TrendingUp } from 'lucide-react';
import { fetchAvailableTrendSkills, compareSkills } from '@/lib/api';
import PageHeader from '@/components/shared/PageHeader';
import EmptyState from '@/components/shared/EmptyState';
import { CHART_COLORS, CHART_AXIS_COLOR } from '@/lib/utils';

export default function TrendsPage() {
  // 1. Fetch available skills
  const { data: available = [], isLoading: loadingSkills } = useQuery({
    queryKey: ['trends-available'],
    queryFn: () => fetchAvailableTrendSkills(50),
  });

  // 2. State for selected skills
  const defaultSelected = available.slice(0, 5).map((s) => s.name);
  const [selected, setSelected] = useState<string[]>([]);
  const activeSkills = selected.length > 0 ? selected : defaultSelected;

  // 3. Fetch comparison data
  const { data: comparison, isLoading: loadingData } = useQuery({
    queryKey: ['trend-compare', activeSkills],
    queryFn: () => compareSkills(activeSkills),
    enabled: activeSkills.length > 0,
  });

  // 4. Format data for Recharts
  const periods = new Set<string>();
  if (comparison) {
    Object.values(comparison).forEach((pts: any) =>
      pts.forEach((p: any) => periods.add(p.period))
    );
  }

  const chartData = Array.from(periods)
    .sort()
    .map((period) => {
      const row: any = { period };
      if (comparison) {
        Object.entries(comparison).forEach(([skill, pts]: [string, any]) => {
          const pt = pts.find((p: any) => p.period === period);
          row[skill] = pt?.job_count ?? 0;
        });
      }
      return row;
    });

  function toggleSkill(name: string) {
    setSelected((prev) =>
      prev.includes(name)
        ? prev.filter((s) => s !== name)
        : prev.length >= 6
          ? prev
          : [...prev, name]
    );
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Trend Analysis"
        subtitle="How skill demand has changed month-over-month"
      />

      {/* Skill Selector Pills */}
      {loadingSkills ? (
        <div className="flex gap-2 flex-wrap">
          {Array.from({ length: 8 }).map((_, i) => (
            <div key={i} className="animate-pulse h-8 w-20 bg-muted rounded-md" />
          ))}
        </div>
      ) : available.length === 0 ? (
        <p className="text-sm text-muted-foreground">No trend data yet.</p>
      ) : (
        <div className="flex gap-2 flex-wrap">
          {available.map((s) => {
            const isOn = activeSkills.includes(s.name);
            return (
              <button
                key={s.name}
                onClick={() => toggleSkill(s.name)}
                className={`px-3 py-1.5 rounded-md text-xs font-medium border transition-colors ${
                  isOn
                    ? 'bg-primary/10 text-primary border-primary/30'
                    : 'bg-muted/30 text-muted-foreground border-border hover:bg-muted/60'
                }`}
              >
                {s.name}
                <span className="ml-1 opacity-50">({s.snapshots})</span>
              </button>
            );
          })}
        </div>
      )}

      {/* Main Chart Section */}
      <div className="rounded-xl border border-border bg-card p-5">
        <h3 className="text-sm font-semibold text-foreground mb-4">Monthly Job Demand</h3>
        {loadingData ? (
          <div className="h-64 w-full animate-pulse bg-muted rounded" />
        ) : chartData.length === 0 ? (
          <EmptyState icon={TrendingUp} title="No data to display" message="Select skills to see trends." />
        ) : (
          <ResponsiveContainer width="100%" height={360}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" vertical={false} />
              <XAxis dataKey="period" tick={{ fontSize: 10, fill: CHART_AXIS_COLOR }} axisLine={false} />
              <YAxis tick={{ fontSize: 10, fill: CHART_AXIS_COLOR }} axisLine={false} />
              <Tooltip contentStyle={{ background: 'hsl(var(--card))', border: '1px solid hsl(var(--border))' }} />
              <Legend />
              {activeSkills.map((skill, i) => (
                <Line
                  key={skill}
                  type="monotone"
                  dataKey={skill}
                  stroke={CHART_COLORS[i % CHART_COLORS.length]}
                  strokeWidth={2}
                  dot={false}
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        )}
      </div>
    </div>
  );
}