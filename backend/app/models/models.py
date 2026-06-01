"""
backend/app/models/models.py
=============================
SQLAlchemy ORM models for all database tables.

Relationships:
    Job ──< JobSkill >── Skill   (many-to-many)
    Job ──> Company              (many-to-one)
    Skill ──< TrendSnapshot      (one-to-many)
"""

from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    Boolean, DateTime, Float, ForeignKey,
    Integer, String, Text, UniqueConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


# ── Job ───────────────────────────────────────────────────────────────────

class Job(Base):
    __tablename__ = "jobs"

    id:               Mapped[int]           = mapped_column(Integer, primary_key=True, index=True)
    external_id:      Mapped[str]           = mapped_column(String(128), nullable=False)
    source:           Mapped[str]           = mapped_column(String(32), nullable=False, index=True)
    title:            Mapped[str]           = mapped_column(String(256), nullable=False)
    company:          Mapped[Optional[str]] = mapped_column(String(256), index=True)
    location:         Mapped[Optional[str]] = mapped_column(String(256))
    country:          Mapped[Optional[str]] = mapped_column(String(8), index=True)
    is_remote:        Mapped[bool]          = mapped_column(Boolean, default=False, index=True)
    employment_type:  Mapped[Optional[str]] = mapped_column(String(32))
    salary_raw:       Mapped[Optional[str]] = mapped_column(String(128))
    salary_min:       Mapped[Optional[float]] = mapped_column(Float)
    salary_max:       Mapped[Optional[float]] = mapped_column(Float)
    salary_currency:  Mapped[str]           = mapped_column(String(8), default="USD")
    description:      Mapped[Optional[str]] = mapped_column(Text)
    url:              Mapped[Optional[str]] = mapped_column(String(1024))
    date_posted:      Mapped[Optional[datetime]] = mapped_column(DateTime, index=True)
    date_collected:   Mapped[datetime]      = mapped_column(DateTime, default=func.now())
    is_active:        Mapped[bool]          = mapped_column(Boolean, default=True)

    # Relationships
    skills: Mapped[List["JobSkill"]] = relationship(
        "JobSkill", back_populates="job", cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint("external_id", "source", name="uq_job_source"),
    )

    def __repr__(self) -> str:
        return f"<Job id={self.id} title={self.title!r} source={self.source!r}>"

    @property
    def salary_midpoint(self) -> Optional[float]:
        """Average of min and max salary, or whichever is available."""
        if self.salary_min and self.salary_max:
            return (self.salary_min + self.salary_max) / 2
        return self.salary_min or self.salary_max


# ── Skill ─────────────────────────────────────────────────────────────────

class Skill(Base):
    __tablename__ = "skills"

    id:         Mapped[int]           = mapped_column(Integer, primary_key=True, index=True)
    name:       Mapped[str]           = mapped_column(String(128), nullable=False, unique=True)
    category:   Mapped[Optional[str]] = mapped_column(String(64))   # language|tool|framework|concept
    aliases:    Mapped[Optional[str]] = mapped_column(Text)          # JSON array
    created_at: Mapped[datetime]      = mapped_column(DateTime, default=func.now())

    # Relationships
    job_links:       Mapped[List["JobSkill"]]       = relationship("JobSkill", back_populates="skill")
    trend_snapshots: Mapped[List["TrendSnapshot"]]  = relationship("TrendSnapshot", back_populates="skill")

    def __repr__(self) -> str:
        return f"<Skill id={self.id} name={self.name!r}>"


# ── JobSkill (bridge) ─────────────────────────────────────────────────────

class JobSkill(Base):
    __tablename__ = "job_skills"

    job_id:    Mapped[int] = mapped_column(ForeignKey("jobs.id", ondelete="CASCADE"), primary_key=True)
    skill_id:  Mapped[int] = mapped_column(ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True)
    frequency: Mapped[int] = mapped_column(Integer, default=1)

    # Relationships
    job:   Mapped["Job"]   = relationship("Job", back_populates="skills")
    skill: Mapped["Skill"] = relationship("Skill", back_populates="job_links")


# ── Company ───────────────────────────────────────────────────────────────

class Company(Base):
    __tablename__ = "companies"

    id:          Mapped[int]           = mapped_column(Integer, primary_key=True, index=True)
    name:        Mapped[str]           = mapped_column(String(256), nullable=False, unique=True, index=True)
    country:     Mapped[Optional[str]] = mapped_column(String(8))
    job_count:   Mapped[int]           = mapped_column(Integer, default=0)
    avg_salary:  Mapped[Optional[float]] = mapped_column(Float)
    last_seen:   Mapped[Optional[datetime]] = mapped_column(DateTime)

    def __repr__(self) -> str:
        return f"<Company id={self.id} name={self.name!r} jobs={self.job_count}>"


# ── TrendSnapshot ─────────────────────────────────────────────────────────

class TrendSnapshot(Base):
    __tablename__ = "trend_snapshots"

    id:          Mapped[int]   = mapped_column(Integer, primary_key=True, index=True)
    skill_id:    Mapped[int]   = mapped_column(ForeignKey("skills.id", ondelete="CASCADE"), index=True)
    period:      Mapped[str]   = mapped_column(String(8), nullable=False)     # 'YYYY-WW' or 'YYYY-MM'
    period_type: Mapped[str]   = mapped_column(String(8), nullable=False)     # 'weekly' | 'monthly'
    job_count:   Mapped[int]   = mapped_column(Integer, nullable=False)
    pct_of_jobs: Mapped[Optional[float]] = mapped_column(Float)
    created_at:  Mapped[datetime] = mapped_column(DateTime, default=func.now())

    # Relationships
    skill: Mapped["Skill"] = relationship("Skill", back_populates="trend_snapshots")

    __table_args__ = (
        UniqueConstraint("skill_id", "period", "period_type", name="uq_trend_period"),
    )


# ── Report ────────────────────────────────────────────────────────────────

class Report(Base):
    __tablename__ = "reports"

    id:           Mapped[int]           = mapped_column(Integer, primary_key=True, index=True)
    title:        Mapped[str]           = mapped_column(String(256), nullable=False)
    report_type:  Mapped[str]           = mapped_column(String(64), nullable=False)
    file_path:    Mapped[Optional[str]] = mapped_column(String(512))
    generated_at: Mapped[datetime]      = mapped_column(DateTime, default=func.now())
    period_start: Mapped[Optional[datetime]] = mapped_column(DateTime)
    period_end:   Mapped[Optional[datetime]] = mapped_column(DateTime)
    summary_json: Mapped[Optional[str]] = mapped_column(Text)   # JSON blob with key stats

    def __repr__(self) -> str:
        return f"<Report id={self.id} type={self.report_type!r}>"
