/**
 * src/pages/AdvisorPage.tsx
 * ──────────────────────────
 * AI Career Advisor — the flagship interactive feature.
 *
 * Users enter their current skills and optional target role.
 * The page calls the backend advisor agent and renders:
 *   - A personalized summary
 *   - Skill gap analysis table
 *   - Recommended learning path (ordered)
 *   - Matching job titles
 *   - Expected salary target
 */

import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { useMutation } from '@tanstack/react-query'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Brain, Plus, X, ArrowRight, ExternalLink,
  Target, DollarSign, Briefcase, TrendingUp,
  Sparkles, ChevronRight,
} from 'lucide-react'
import { fetchCareerAdvice } from '@/lib/api'
import type { CareerAdviceRequest, CareerAdviceResponse } from '@/types/api'
import PageHeader  from '@/components/shared/PageHeader'
import SkillBadge  from '@/components/shared/SkillBadge'
import { formatSalary, formatNumber } from '@/lib/utils'

const ROLE_OPTIONS = [
  'Data Analyst', 'Data Scientist', 'ML Engineer',
  'Data Engineer', 'AI Engineer', 'Business Analyst',
]

const SUGGESTED_SKILLS = [
  'python', 'sql', 'r', 'tableau', 'power bi', 'excel',
  'machine learning', 'statistics', 'pandas', 'spark',
  'aws', 'docker', 'pytorch', 'tensorflow', 'dbt', 'airflow',
]

const GROWTH_COLORS: Record<string, string> = {
  '🔥 Hot':     'text-orange-400 bg-orange-500/10 border-orange-500/20',
  '📈 Growing': 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20',
  '→ Stable':   'text-blue-400 bg-blue-500/10 border-blue-500/20',
  '📉 Declining':'text-red-400 bg-red-500/10 border-red-500/20',
}

export default function AdvisorPage() {
  const [currentSkills, setCurrentSkills] = useState<string[]>([])
  const [skillInput, setSkillInput]       = useState('')
  const [targetRole, setTargetRole]       = useState('')
  const [result, setResult]               = useState<CareerAdviceResponse | null>(null)

  const mutation = useMutation({
    mutationFn: fetchCareerAdvice,
    onSuccess:  (data) => setResult(data),
  })

  function addSkill(skill: string) {
    const normalized = skill.trim().toLowerCase()
    if (normalized && !currentSkills.includes(normalized)) {
      setCurrentSkills((prev) => [...prev, normalized])
    }
    setSkillInput('')
  }

  function removeSkill(skill: string) {
    setCurrentSkills((prev) => prev.filter((s) => s !== skill))
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLInputElement>) {
    if (e.key === 'Enter' || e.key === ',') {
      e.preventDefault()
      if (skillInput.trim()) addSkill(skillInput)
    }
  }

  function handleSubmit() {
    if (!currentSkills.length) return
    const payload: CareerAdviceRequest = {
      current_skills:   currentSkills,
      target_role:      targetRole || undefined,
    }
    mutation.mutate(payload)
  }

  return (
    <div className="space-y-6 max-w-4xl">
      <PageHeader
        title="AI Career Advisor"
        subtitle="Tell the system what you know — get personalized, market-data-driven learning recommendations"
      />

      {/* ── Input card ─────────────────────────────────────────────────── */}
      <div className="rounded-xl border border-border bg-card p-6">
        <div className="flex items-center gap-2 mb-5">
          <div className="w-8 h-8 rounded-lg bg-primary/10 flex items-center justify-center">
            <Brain className="w-4 h-4 text-primary" />
          </div>
          <div>
            <p className="text-sm font-semibold text-foreground">Your Current Skills</p>
            <p className="text-xs text-muted-foreground">Type a skill and press Enter, or click suggestions below</p>
          </div>
        </div>

        {/* Skills input */}
        <div className="flex flex-wrap gap-2 p-3 rounded-lg border border-border bg-background min-h-[52px] mb-3 focus-within:ring-1 focus-within:ring-primary/50">
          {currentSkills.map((skill) => (
            <span key={skill} className="inline-flex items-center gap-1 px-2 py-1 rounded-md bg-primary/10 border border-primary/20 text-xs font-medium text-primary">
              {skill}
              <button onClick={() => removeSkill(skill)} className="hover:text-primary/60 transition-colors">
                <X className="w-3 h-3" />
              </button>
            </span>
          ))}
          <input
            type="text"
            value={skillInput}
            onChange={(e) => setSkillInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={currentSkills.length === 0 ? 'python, sql, tableau…' : ''}
            className="flex-1 min-w-[120px] text-xs bg-transparent border-none outline-none text-foreground placeholder:text-muted-foreground"
          />
        </div>

        {/* Suggested skills */}
        <div className="flex flex-wrap gap-1.5 mb-5">
          {SUGGESTED_SKILLS.filter((s) => !currentSkills.includes(s)).slice(0, 12).map((skill) => (
            <button
              key={skill}
              onClick={() => addSkill(skill)}
              className="inline-flex items-center gap-1 px-2 py-1 rounded-md bg-muted/50 hover:bg-muted text-xs text-muted-foreground hover:text-foreground border border-border transition-colors"
            >
              <Plus className="w-2.5 h-2.5" />
              {skill}
            </button>
          ))}
        </div>

        {/* Target role */}
        <div className="mb-5">
          <label className="block text-xs font-medium text-muted-foreground mb-1.5">
            Target Role <span className="text-muted-foreground/60 font-normal">(optional)</span>
          </label>
          <div className="flex flex-wrap gap-2">
            {ROLE_OPTIONS.map((role) => (
              <button
                key={role}
                onClick={() => setTargetRole(targetRole === role ? '' : role)}
                className={`px-3 py-1.5 rounded-md text-xs font-medium border transition-colors ${
                  targetRole === role
                    ? 'bg-primary/10 text-primary border-primary/30'
                    : 'bg-muted/30 text-muted-foreground border-border hover:bg-muted/60'
                }`}
              >
                {role}
              </button>
            ))}
          </div>
        </div>

        {/* Submit */}
        <button
          onClick={handleSubmit}
          disabled={!currentSkills.length || mutation.isPending}
          className="flex items-center gap-2 px-5 py-2.5 rounded-lg bg-primary text-white text-sm font-medium hover:bg-primary/90 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {mutation.isPending ? (
            <>
              <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              Analyzing market data…
            </>
          ) : (
            <>
              <Sparkles className="w-4 h-4" />
              Get Career Advice
              <ArrowRight className="w-4 h-4" />
            </>
          )}
        </button>

        {mutation.isError && (
          <p className="mt-3 text-xs text-red-400">
            {(mutation.error as Error).message}
          </p>
        )}
      </div>

      {/* ── Results ────────────────────────────────────────────────────── */}
      <AnimatePresence>
        {result && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-4"
          >
            {/* Summary */}
            <div className="rounded-xl border border-primary/20 bg-primary/5 p-5">
              <div className="flex items-start gap-3">
                <Sparkles className="w-5 h-5 text-primary flex-shrink-0 mt-0.5" />
                <p className="text-sm text-foreground leading-relaxed">{result.summary}</p>
              </div>
            </div>

            {/* Stats row */}
            <div className="grid grid-cols-3 gap-3">
              <div className="rounded-xl border border-border bg-card p-4 text-center">
                <Target className="w-5 h-5 text-muted-foreground mx-auto mb-2" />
                <p className="text-xl font-semibold text-foreground">{result.skill_gaps.length}</p>
                <p className="text-xs text-muted-foreground">Skill gaps found</p>
              </div>
              <div className="rounded-xl border border-border bg-card p-4 text-center">
                <Briefcase className="w-5 h-5 text-muted-foreground mx-auto mb-2" />
                <p className="text-xl font-semibold text-foreground">{result.matching_job_titles.length}</p>
                <p className="text-xs text-muted-foreground">Matching roles</p>
              </div>
              <div className="rounded-xl border border-border bg-card p-4 text-center">
                <DollarSign className="w-5 h-5 text-muted-foreground mx-auto mb-2" />
                <p className="text-xl font-semibold text-foreground">
                  {result.avg_salary_target ? formatSalary(result.avg_salary_target, true) : '—'}
                </p>
                <p className="text-xs text-muted-foreground">Target avg salary</p>
              </div>
            </div>

            {/* Main content grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">

              {/* Recommended learning path */}
              <div className="rounded-xl border border-border bg-card p-5">
                <h3 className="text-sm font-semibold text-foreground mb-3 flex items-center gap-2">
                  <TrendingUp className="w-4 h-4 text-primary" />
                  Recommended Learning Path
                </h3>
                <ol className="space-y-2">
                  {result.recommended_path.map((skill, i) => {
                    const gap = result.skill_gaps.find((g) => g.skill === skill)
                    return (
                      <li key={skill} className="flex items-center gap-3 p-2.5 rounded-lg bg-muted/30">
                        <span className="flex-shrink-0 w-6 h-6 rounded-full bg-primary/10 text-primary text-xs font-semibold flex items-center justify-center">
                          {i + 1}
                        </span>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2">
                            <span className="text-sm font-medium text-foreground">{skill}</span>
                            {gap && (
                              <span className={`text-xs px-1.5 py-0.5 rounded border ${GROWTH_COLORS[gap.growth_label] ?? 'text-muted-foreground bg-muted border-border'}`}>
                                {gap.growth_label}
                              </span>
                            )}
                          </div>
                          {gap && (
                            <p className="text-xs text-muted-foreground">
                              Rank #{gap.demand_rank} · {formatNumber(gap.demand_count)} jobs
                            </p>
                          )}
                        </div>
                        {gap?.learning_link && (
                          <a href={gap.learning_link} target="_blank" rel="noopener noreferrer"
                            className="text-muted-foreground hover:text-primary transition-colors">
                            <ExternalLink className="w-3.5 h-3.5" />
                          </a>
                        )}
                      </li>
                    )
                  })}
                </ol>
              </div>

              {/* Skill gaps + matching titles */}
              <div className="space-y-4">
                {/* Skill gap table */}
                <div className="rounded-xl border border-border bg-card p-5">
                  <h3 className="text-sm font-semibold text-foreground mb-3 flex items-center gap-2">
                    <Target className="w-4 h-4 text-primary" />
                    Top Skill Gaps
                  </h3>
                  <div className="space-y-2">
                    {result.skill_gaps.slice(0, 6).map((gap) => (
                      <div key={gap.skill} className="flex items-center gap-2">
                        <ChevronRight className="w-3 h-3 text-muted-foreground flex-shrink-0" />
                        <span className="text-xs text-foreground font-mono flex-1">{gap.skill}</span>
                        <span className={`text-xs px-1.5 py-0.5 rounded border flex-shrink-0 ${GROWTH_COLORS[gap.growth_label] ?? ''}`}>
                          {gap.growth_label}
                        </span>
                        <span className="text-xs text-muted-foreground tabular-nums flex-shrink-0">
                          {formatNumber(gap.demand_count)}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Matching roles */}
                <div className="rounded-xl border border-border bg-card p-5">
                  <h3 className="text-sm font-semibold text-foreground mb-3 flex items-center gap-2">
                    <Briefcase className="w-4 h-4 text-primary" />
                    Matching Job Titles
                  </h3>
                  <div className="space-y-1.5">
                    {result.matching_job_titles.map((title) => (
                      <div key={title} className="flex items-center gap-2 text-sm text-muted-foreground">
                        <div className="w-1.5 h-1.5 rounded-full bg-primary/50 flex-shrink-0" />
                        {title}
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
