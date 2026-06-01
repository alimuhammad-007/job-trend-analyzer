"""
backend/app/services/agents/forecast_agent.py
===============================================
Agent 4: Trend Forecast

Uses Facebook Prophet for time-series forecasting of skill demand.
Falls back to linear regression (scikit-learn) if Prophet isn't installed.

Both produce the same output schema: historical points + forecast points
with confidence intervals.
"""

import logging
from datetime import datetime
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import Skill, TrendSnapshot
from app.schemas.schemas import ForecastPoint, SkillForecast, TrendPoint

logger = logging.getLogger(__name__)


class ForecastAgent:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def forecast(self, skill_name: str, periods: int = 6) -> SkillForecast:
        """
        Forecast future demand for a skill.

        Args:
            skill_name: Canonical skill name.
            periods:    Number of future monthly periods to predict.

        Returns:
            SkillForecast with historical data and predictions.
        """
        # ── Fetch historical snapshots ────────────────────────────────────
        skill = (
            await self.db.execute(
                select(Skill).where(Skill.name == skill_name.lower())
            )
        ).scalar_one_or_none()

        if not skill:
            return self._empty_forecast(skill_name)

        stmt = (
            select(TrendSnapshot)
            .where(
                TrendSnapshot.skill_id == skill.id,
                TrendSnapshot.period_type == "monthly",
            )
            .order_by(TrendSnapshot.period)
        )
        snaps = (await self.db.execute(stmt)).scalars().all()

        if len(snaps) < 3:
            logger.info("Forecast: insufficient data for %s (%d points)", skill_name, len(snaps))
            return self._empty_forecast(skill_name)

        historical = [
            TrendPoint(
                period=s.period,
                period_type="monthly",
                job_count=s.job_count,
                pct_of_jobs=s.pct_of_jobs,
            )
            for s in snaps
        ]

        # ── Run forecast ──────────────────────────────────────────────────
        forecast_points = self._run_forecast(snaps, periods)

        # ── Trend label ───────────────────────────────────────────────────
        trend_label = self._compute_trend_label(snaps, forecast_points)
        confidence = self._compute_confidence(snaps)

        return SkillForecast(
            skill=skill_name,
            historical=historical,
            forecast=forecast_points,
            trend_label=trend_label,
            confidence_pct=confidence,
        )

    # ── Forecasting engines ───────────────────────────────────────────────

    def _run_forecast(self, snaps, periods: int) -> list[ForecastPoint]:
        """Try Prophet, fall back to linear regression."""
        try:
            return self._prophet_forecast(snaps, periods)
        except Exception as e:
            logger.debug("Prophet unavailable (%s), using linear fallback", e)
            return self._linear_forecast(snaps, periods)

    def _prophet_forecast(self, snaps, periods: int) -> list[ForecastPoint]:
        """Facebook Prophet forecast."""
        from prophet import Prophet   # type: ignore
        import pandas as pd

        df = pd.DataFrame([
            {"ds": datetime.strptime(s.period, "%Y-%m"), "y": float(s.job_count)}
            for s in snaps
        ])

        m = Prophet(
            yearly_seasonality=False,
            weekly_seasonality=False,
            daily_seasonality=False,
            interval_width=0.80,
            changepoint_prior_scale=0.05,
        )
        m.fit(df)

        future = m.make_future_dataframe(periods=periods, freq="MS")
        forecast = m.predict(future)
        future_rows = forecast.tail(periods)

        return [
            ForecastPoint(
                period=row["ds"].strftime("%Y-%m"),
                predicted=max(0.0, round(row["yhat"], 1)),
                lower=max(0.0, round(row["yhat_lower"], 1)),
                upper=max(0.0, round(row["yhat_upper"], 1)),
            )
            for _, row in future_rows.iterrows()
        ]

    def _linear_forecast(self, snaps, periods: int) -> list[ForecastPoint]:
        """Simple linear regression fallback (always available)."""
        import numpy as np

        x = np.arange(len(snaps), dtype=float)
        y = np.array([float(s.job_count) for s in snaps])

        # Fit least-squares line
        coeffs = np.polyfit(x, y, 1)
        slope, intercept = coeffs

        # Compute residual std for confidence interval
        y_pred = np.polyval(coeffs, x)
        residual_std = float(np.std(y - y_pred))
        margin = residual_std * 1.28   # ~80% CI

        # Get last period and generate future periods
        last_period = snaps[-1].period   # "YYYY-MM"
        year, month = int(last_period[:4]), int(last_period[5:7])

        points = []
        for i in range(1, periods + 1):
            month += 1
            if month > 12:
                month = 1
                year += 1
            future_period = f"{year:04d}-{month:02d}"
            x_future = len(snaps) - 1 + i
            predicted = max(0.0, round(float(np.polyval(coeffs, x_future)), 1))
            points.append(
                ForecastPoint(
                    period=future_period,
                    predicted=predicted,
                    lower=max(0.0, round(predicted - margin, 1)),
                    upper=round(predicted + margin, 1),
                )
            )
        return points

    # ── Label helpers ─────────────────────────────────────────────────────

    def _compute_trend_label(self, snaps, forecast: list[ForecastPoint]) -> str:
        if not forecast or not snaps:
            return "Insufficient data"

        current = float(snaps[-1].job_count)
        predicted_end = forecast[-1].predicted

        if current == 0:
            return "New skill"

        change_pct = (predicted_end - current) / current * 100

        if change_pct > 30:
            return "🚀 Surging"
        if change_pct > 10:
            return "📈 Growing fast"
        if change_pct > 0:
            return "📊 Growing"
        if change_pct > -10:
            return "→ Stable"
        return "📉 Declining"

    def _compute_confidence(self, snaps) -> float:
        """Confidence % based on data volume — more points = more confident."""
        n = len(snaps)
        if n >= 12:
            return 85.0
        if n >= 6:
            return 70.0
        if n >= 3:
            return 55.0
        return 40.0

    def _empty_forecast(self, skill_name: str) -> SkillForecast:
        return SkillForecast(
            skill=skill_name,
            historical=[],
            forecast=[],
            trend_label="Insufficient data",
            confidence_pct=0.0,
        )
