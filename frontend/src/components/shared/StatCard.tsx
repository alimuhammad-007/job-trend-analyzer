/**
 * StatCard — metric summary card used on the dashboard.
 * Shows an icon, label, value, and optional change indicator.
 */
import { type LucideIcon } from 'lucide-react'
import { motion } from 'framer-motion'
import { cn } from '@/lib/utils'

interface StatCardProps {
  label:      string
  value:      string | number
  icon:       LucideIcon
  change?:    number        // % change — positive = green, negative = red
  subtext?:   string
  className?: string
  loading?:   boolean
}

export default function StatCard({ label, value, icon: Icon, change, subtext, className, loading }: StatCardProps) {
  if (loading) return <StatCardSkeleton />

  const isPositive = change != null && change > 0
  const isNegative = change != null && change < 0

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      className={cn(
        'relative p-5 rounded-xl border border-border bg-card overflow-hidden group hover:border-border/80 transition-colors',
        className
      )}
    >
      {/* Subtle glow on hover */}
      <div className="absolute inset-0 bg-gradient-to-br from-primary/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none rounded-xl" />

      <div className="flex items-start justify-between">
        <div className="flex-1 min-w-0">
          <p className="text-xs font-medium text-muted-foreground uppercase tracking-wider mb-1">{label}</p>
          <p className="stat-number text-foreground">{value}</p>
          {subtext && <p className="text-xs text-muted-foreground mt-1">{subtext}</p>}
          {change != null && (
            <span className={cn('inline-flex items-center gap-0.5 text-xs font-medium mt-1.5',
              isPositive ? 'text-emerald-400' : isNegative ? 'text-red-400' : 'text-muted-foreground'
            )}>
              {isPositive ? '↑' : isNegative ? '↓' : '→'}
              {Math.abs(change).toFixed(1)}% vs last month
            </span>
          )}
        </div>
        <div className="flex-shrink-0 w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center ml-4">
          <Icon className="w-5 h-5 text-primary" />
        </div>
      </div>
    </motion.div>
  )
}

function StatCardSkeleton() {
  return (
    <div className="p-5 rounded-xl border border-border bg-card space-y-3">
      <div className="skeleton h-3 w-20 rounded" />
      <div className="skeleton h-8 w-28 rounded" />
      <div className="skeleton h-3 w-16 rounded" />
    </div>
  )
}
