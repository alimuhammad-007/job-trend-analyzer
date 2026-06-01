"""
backend/app/schemas/schemas.py
================================
Pydantic v2 schemas for API request validation and response serialization.

Pattern:
  - <Model>Base    : shared fields
  - <Model>Create  : fields accepted on POST (excludes server-set fields)
  - <Model>Update  : optional fields accepted on PATCH
  - <Model>Out     : fields returned in API responses
  - <Model>Summary : slimmer version for list endpoints
"""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


# ── Shared config ─────────────────────────────────────────────────────────

class _Base(BaseModel):
    model_config = ConfigDict(from_attributes=True)    # Allow ORM → schema conversion


# ── Skill ─────────────────────────────────────────────────────────────────

class SkillOut(_Base):
    id:       int
    name:     str
    category: Optional[str] = None


class SkillWithCount(_Base):
    """Skill + how many jobs mention it."""
    id:        int
    name:      str
    category:  Optional[str] = None
    job_count: int
    pct:       Optional[float] = Field(None, description="Percentage of all jobs")


# ── Job ───────────────────────────────────────────────────────────────────

class JobSummary(_Base):
    """Slim job representation for list views."""
    id:              int
    title:           str
    company:         Optional[str] = None
    location:        Optional[str] = None
    country:         Optional[str] = None
    is_remote:       bool
    employment_type: Optional[str] = None
    salary_min:      Optional[float] = None
    salary_max:      Optional[float] = None
    salary_currency: str = "USD"
    source:          str
    date_posted:     Optional[datetime] = None
    skills:          List[str] = Field(default_factory=list)


class JobOut(JobSummary):
    """Full job with description — used on detail view."""
    salary_raw:    Optional[str] = None
    description:   Optional[str] = None
    url:           Optional[str] = None
    date_collected: datetime


# ── Company ───────────────────────────────────────────────────────────────

class CompanyOut(_Base):
    id:         int
    name:       str
    country:    Optional[str] = None
    job_count:  int
    avg_salary: Optional[float] = None
    last_seen:  Optional[datetime] = None


# ── Trend ─────────────────────────────────────────────────────────────────

class TrendPoint(_Base):
    """Single data point in a time-series trend."""
    period:      str
    period_type: str
    job_count:   int
    pct_of_jobs: Optional[float] = None


class SkillTrend(_Base):
    """Skill + its time-series data points."""
    skill:  SkillOut
    points: List[TrendPoint]


class TrendComparison(BaseModel):
    """Multi-skill comparison for the trend chart."""
    skills: List[str]
    series: List[SkillTrend]


# ── Salary ────────────────────────────────────────────────────────────────

class SalaryBySkill(BaseModel):
    skill:      str
    avg_salary: float
    min_salary: float
    max_salary: float
    job_count:  int


class SalaryByCountry(BaseModel):
    country:    str
    avg_salary: float
    job_count:  int


class SalaryDistribution(BaseModel):
    buckets:    List[str]
    counts:     List[int]
    currency:   str = "USD"


# ── Dashboard Overview ────────────────────────────────────────────────────

class DashboardStats(BaseModel):
    total_jobs:           int
    jobs_last_7_days:     int
    jobs_last_30_days:    int
    total_companies:      int
    total_skills_tracked: int
    remote_pct:           float
    top_skills:           List[SkillWithCount]
    top_companies:        List[CompanyOut]
    hiring_growth_pct:    float           # % change vs prior period
    last_updated:         datetime


# ── Geographic ────────────────────────────────────────────────────────────

class CountryStats(BaseModel):
    country:      str
    job_count:    int
    remote_count: int
    avg_salary:   Optional[float] = None
    top_skills:   List[str] = Field(default_factory=list)


# ── Forecast ─────────────────────────────────────────────────────────────

class ForecastPoint(BaseModel):
    period:     str
    predicted:  float
    lower:      float
    upper:      float


class SkillForecast(BaseModel):
    skill:          str
    historical:     List[TrendPoint]
    forecast:       List[ForecastPoint]
    trend_label:    str      # "Growing fast", "Stable", "Declining"
    confidence_pct: float


# ── AI Career Advisor ─────────────────────────────────────────────────────

class CareerAdviceRequest(BaseModel):
    current_skills:   List[str] = Field(..., min_length=1)
    target_role:      Optional[str] = None
    experience_years: Optional[int] = None


class SkillGap(BaseModel):
    skill:         str
    demand_rank:   int        # Rank by job_count (1 = most demanded)
    demand_count:  int
    growth_label:  str        # "🔥 Hot", "📈 Growing", "→ Stable"
    learning_link: Optional[str] = None


class CareerAdviceResponse(BaseModel):
    summary:             str
    skill_gaps:          List[SkillGap]
    recommended_path:    List[str]       # Ordered list of skills to learn
    matching_job_titles: List[str]
    avg_salary_target:   Optional[float] = None


# ── Pagination ────────────────────────────────────────────────────────────

class PaginatedJobs(BaseModel):
    items:       List[JobSummary]
    total:       int
    page:        int
    page_size:   int
    total_pages: int


# ── Filters (query params) ────────────────────────────────────────────────

class JobFilters(BaseModel):
    """Query filters applied on the /jobs endpoint."""
    search:          Optional[str]  = None
    country:         Optional[str]  = None
    is_remote:       Optional[bool] = None
    employment_type: Optional[str]  = None
    salary_min:      Optional[float] = None
    salary_max:      Optional[float] = None
    source:          Optional[str]  = None
    skills:          Optional[List[str]] = None
    date_from:       Optional[datetime] = None
    date_to:         Optional[datetime] = None
    page:            int = Field(1, ge=1)
    page_size:       int = Field(20, ge=1, le=100)


# ── Generic responses ─────────────────────────────────────────────────────

class MessageResponse(BaseModel):
    message: str
    success: bool = True


class ErrorResponse(BaseModel):
    detail:    str
    error_code: Optional[str] = None
