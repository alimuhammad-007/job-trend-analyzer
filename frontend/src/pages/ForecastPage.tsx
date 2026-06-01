/**
 * src/pages/ForecastPage.tsx
 * ───────────────────────────
 * Skill demand forecasting page.
 */
import { useState, useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import { 
  ComposedChart, Line, Area, XAxis, YAxis, 
  Tooltip, ResponsiveContainer, Legend, CartesianGrid 
} from 'recharts';
import { BarChart3 } from 'lucide-react';
import { fetchForecastableSkills, fetchSkillForecast } from '@/lib/api';
import PageHeader from '@/components/shared/PageHeader';
import EmptyState from '@/components/shared/EmptyState';
import { CHART_COLORS, CHART_AXIS_COLOR } from '@/lib/utils';

export default function ForecastPage() {
  // 1. Fetch skills that have enough data points (min 3)
  const { data: skills = [], isLoading: loadingSkills } = useQuery({
    queryKey: ['forecastable-skills'],
    queryFn: () => fetchForecastableSkills(3),
  });

  const [skill, setSkill] = useState<string | null>(null);

  // Auto-select first skill once list loads
  useEffect(() => {
    if (skills.length > 0 && !skill) setSkill(skills[0].name);
  }, [skills]);

  // 2. Fetch forecast data for the selected skill
  const { data: forecast, isLoading: loadingForecast } = useQuery({
    queryKey: ['forecast', skill],
    queryFn: () => fetchSkillForecast(skill!, 6),
    enabled: !!skill,
  });

  // 3. Format data for ComposedChart (Historical + Forecast)
  const chartData = [
    ...(forecast?.historical.map((p: any) => ({
      period: p.period,
      historical: p.job_count,
    })) ?? []),
    ...(forecast?.forecast.map((p: any) => ({
      period: p.period,
      forecast: p.predicted,
      lower: p.lower,
      upper: p.upper,
    })) ?? []),
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Forecasting"
        subtitle="Predicted skill demand over the next 6 months"
      />

      {/* Skill selector */}
      {loadingSkills ? (
        <div className="flex gap-2 flex-wrap">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="animate-pulse h-8 w-20 bg-muted rounded-md" />
          ))}
        </div>
      ) : skills.length === 0 ? (
        <p className="text-sm text-muted-foreground">
          No forecastable skills yet — you need at least 3 months of data.
        </p>
      ) : (
        <div className="flex gap-2 flex-wrap">
          {skills.map((s) => (
            <button
              key={s.name}
              onClick={() => setSkill(s.name)}
              className={`px-3 py-1.5 rounded-md text-xs font-medium border transition-colors ${
                skill === s.name
                  ? 'bg-primary/10 text-primary border-primary/30'
                  : 'bg-muted/30 text-muted-foreground border-border hover:bg-muted/60'
              }`}
            >
              {s.name}
              <span className="ml-1 opacity-40">{s.data_points}mo</span>
            </button>
          ))}
        </div>
      )}

      {/* Forecast chart section */}
      <div className="rounded-xl border border-border bg-card p-5">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-semibold text-foreground capitalize">
            {skill ?? '—'} demand forecast
          </h3>
          {forecast && (
            <div className="flex items-center gap-3 text-xs text-muted-foreground">
              <span className="px-2 py-1 rounded-md bg-muted/50 border border-border">
                {forecast.trend_label}
              </span>
              <span>{forecast.confidence_pct}% confidence</span>
            </div>
          )}
        </div>

        {loadingForecast ? (
          <div className="h-64 w-full animate-pulse bg-muted rounded" />
        ) : !skill || chartData.length === 0 ? (
          <EmptyState
            icon={BarChart3}
            title="No data to forecast"
            message="Select a skill with at least 3 months of trend data."
          />
        ) : (
          <ResponsiveContainer width="100%" height={320}>
            <ComposedChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" vertical={false} />
              <XAxis dataKey="period" tick={{ fontSize: 10, fill: CHART_AXIS_COLOR }} axisLine={false} />
              <YAxis tick={{ fontSize: 10, fill: CHART_AXIS_COLOR }} axisLine={false} />
              <Tooltip contentStyle={{ background: 'hsl(var(--card))', border: '1px solid hsl(var(--border))' }} />
              <Legend />
              
              <Area type="monotone" dataKey="upper" fill={CHART_COLORS[1]} stroke="none" opacity={0.15} legendType="none" />
              <Area type="monotone" dataKey="lower" fill="hsl(var(--background))" stroke="none" legendType="none" />
              
              <Line type="monotone" dataKey="historical" stroke={CHART_COLORS[0]} strokeWidth={2} dot={false} name="Historical" />
              <Line type="monotone" dataKey="forecast" stroke={CHART_COLORS[1]} strokeWidth={2} strokeDasharray="5 5" dot={false} name="Forecast" />
            </ComposedChart>
          </ResponsiveContainer>
        )}
      </div>
    </div>
  );
}