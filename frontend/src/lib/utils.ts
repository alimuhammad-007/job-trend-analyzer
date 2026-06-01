/**
 * src/lib/utils.ts — shared utility functions
 */
import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

/** Merge Tailwind classes safely. Use everywhere instead of bare template strings. */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

/** Format a number as USD salary — "$120,000" or "$120k" */
export function formatSalary(value: number | null | undefined, compact = false): string {
  if (value == null) return '—'
  if (compact) {
    if (value >= 1_000_000) return `$${(value / 1_000_000).toFixed(1)}M`
    if (value >= 1_000)     return `$${Math.round(value / 1_000)}k`
  }
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 }).format(value)
}

/** Format a large number with commas — "12,345" */
export function formatNumber(value: number | null | undefined): string {
  if (value == null) return '—'
  return new Intl.NumberFormat('en-US').format(value)
}

/** Format a percentage — "42.3%" */
export function formatPct(value: number | null | undefined, decimals = 1): string {
  if (value == null) return '—'
  return `${value.toFixed(decimals)}%`
}

/** Map ISO country code to emoji flag */
export function countryFlag(code: string | null | undefined): string {
  if (!code || code === 'remote') return '🌐'
  const base = 0x1F1E6
  return Array.from(code.toUpperCase())
    .map((c) => String.fromCodePoint(base + c.charCodeAt(0) - 65))
    .join('')
}

/** Relative time — "2 days ago" */
export function timeAgo(dateStr: string | null | undefined): string {
  if (!dateStr) return '—'
  const diff = Date.now() - new Date(dateStr).getTime()
  const mins  = Math.floor(diff / 60_000)
  const hours = Math.floor(diff / 3_600_000)
  const days  = Math.floor(diff / 86_400_000)
  if (mins  < 60)  return `${mins}m ago`
  if (hours < 24)  return `${hours}h ago`
  if (days  < 30)  return `${days}d ago`
  return new Date(dateStr).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
}

/** Truncate text with ellipsis */
export function truncate(text: string | null | undefined, maxLen = 80): string {
  if (!text) return ''
  return text.length <= maxLen ? text : text.slice(0, maxLen - 1) + '…'
}

/** Chart color palette — consistent across all charts */
export const CHART_COLORS = [
  'hsl(262, 80%, 65%)',   // purple (primary)
  'hsl(173, 58%, 45%)',   // teal
  'hsl(211, 90%, 60%)',   // blue
  'hsl(43,  96%, 56%)',   // amber
  'hsl(339, 75%, 58%)',   // pink
  'hsl(151, 55%, 45%)',   // green
  'hsl(17,  80%, 55%)',   // orange
]

export const CHART_GRID_COLOR = 'hsl(220, 13%, 20%)'
export const CHART_AXIS_COLOR = 'hsl(220, 9%, 46%)'
