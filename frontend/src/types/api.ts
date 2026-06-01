/**
 * src/types/api.ts
 * ─────────────────
 * TypeScript interfaces that mirror the backend Pydantic schemas exactly.
 * Keep these in sync with backend/app/schemas/schemas.py.
 */

// ── Shared ────────────────────────────────────────────────────────────────

export interface SkillOut {
  id: number
  name: string
  category: string | null
}

export interface SkillWithCount extends SkillOut {
  job_count: number
  pct: number | null
}

// ── Jobs ──────────────────────────────────────────────────────────────────

export interface JobSummary {
  id: number
  title: string
  company: string | null
  location: string | null
  country: string | null
  is_remote: boolean
  employment_type: string | null
  salary_min: number | null
  salary_max: number | null
  salary_currency: string
  source: string
  date_posted: string | null
  skills: string[]
}

export interface JobOut extends JobSummary {
  salary_raw: string | null
  description: string | null
  url: string | null
  date_collected: string
}

export interface PaginatedJobs {
  items: JobSummary[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface JobFilters {
  search?: string
  country?: string
  is_remote?: boolean
  employment_type?: string
  salary_min?: number
  salary_max?: number
  source?: string
  skill?: string
  page?: number
  page_size?: number
  sort_by?: 'date_posted' | 'salary_min' | 'salary_max'
  sort_order?: 'asc' | 'desc'
}

// ── Company ───────────────────────────────────────────────────────────────

export interface CompanyOut {
  id: number
  name: string
  country: string | null
  job_count: number
  avg_salary: number | null
  last_seen: string | null
}

// ── Salary ────────────────────────────────────────────────────────────────

export interface SalaryBySkill {
  skill: string
  avg_salary: number
  min_salary: number
  max_salary: number
  job_count: number
}

export interface SalaryByCountry {
  country: string
  avg_salary: number
  job_count: number
}

export interface SalaryDistribution {
  buckets: string[]
  counts: number[]
  currency: string
}

// ── Dashboard ─────────────────────────────────────────────────────────────

export interface DashboardStats {
  total_jobs: number
  jobs_last_7_days: number
  jobs_last_30_days: number
  total_companies: number
  total_skills_tracked: number
  remote_pct: number
  top_skills: SkillWithCount[]
  top_companies: CompanyOut[]
  hiring_growth_pct: number
  last_updated: string
}

// ── Trends ────────────────────────────────────────────────────────────────

export interface TrendPoint {
  period: string
  period_type: string
  job_count: number
  pct_of_jobs: number | null
}

export interface SkillTrend {
  skill: SkillOut
  points: TrendPoint[]
}

// ── Forecast ─────────────────────────────────────────────────────────────

export interface ForecastPoint {
  period: string
  predicted: number
  lower: number
  upper: number
}

export interface SkillForecast {
  skill: string
  historical: TrendPoint[]
  forecast: ForecastPoint[]
  trend_label: string
  confidence_pct: number
}

// ── Geographic ────────────────────────────────────────────────────────────

export interface CountryData {
  country: string
  job_count: number
  remote_count: number
  avg_salary: number | null
}

export interface RemoteVsOnsite {
  remote: number
  onsite: number
  total: number
  remote_pct: number
}

// ── Career Advisor ────────────────────────────────────────────────────────

export interface CareerAdviceRequest {
  current_skills: string[]
  target_role?: string
  experience_years?: number
}

export interface SkillGap {
  skill: string
  demand_rank: number
  demand_count: number
  growth_label: string
  learning_link: string | null
}

export interface CareerAdviceResponse {
  summary: string
  skill_gaps: SkillGap[]
  recommended_path: string[]
  matching_job_titles: string[]
  avg_salary_target: number | null
}

// ── Reports ───────────────────────────────────────────────────────────────

export interface Report {
  id: number
  title: string
  type: string
  generated_at: string
}
