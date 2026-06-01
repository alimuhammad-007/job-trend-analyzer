/**
 * src/components/layout/TopBar.tsx
 */
import { useState } from 'react'
import { useLocation } from 'react-router-dom'
import { Search, RefreshCw, Sun, Moon, Play } from 'lucide-react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { triggerCollection } from '@/lib/api'
import { useAppStore } from '@/stores/useAppStore'

const PAGE_TITLES: Record<string, string> = {
  '/dashboard':  'Overview',
  '/jobs':       'Job Listings',
  '/skills':     'Skill Demand Analytics',
  '/salary':     'Salary Intelligence',
  '/companies':  'Company Insights',
  '/geographic': 'Geographic Insights',
  '/trends':     'Trend Analysis',
  '/forecast':   'Forecasting',
  '/advisor':    'AI Career Advisor',
  '/reports':    'Reports Center',
}

export default function TopBar() {
  const location = useLocation()
  const { theme, setTheme } = useAppStore()
  const [search, setSearch] = useState('')
  const queryClient = useQueryClient()

  const pageTitle = PAGE_TITLES[location.pathname] ?? 'Job Trend Analyzer'

  const collectMutation = useMutation({
    mutationFn: triggerCollection,
    onSuccess: () => {
      toast.success('Data collection started in background')
      // Invalidate all queries so they refetch after collection
      setTimeout(() => queryClient.invalidateQueries(), 30_000)
    },
    onError: (err: Error) => toast.error(`Collection failed: ${err.message}`),
  })

  return (
    <header className="flex-shrink-0 flex items-center justify-between h-14 px-6 border-b border-border bg-background/80 backdrop-blur-sm">
      {/* Page title */}
      <div>
        <h1 className="text-sm font-semibold text-foreground">{pageTitle}</h1>
        <p className="text-xs text-muted-foreground">
          {new Date().toLocaleDateString('en-US', { weekday: 'short', year: 'numeric', month: 'short', day: 'numeric' })}
        </p>
      </div>

      {/* Actions */}
      <div className="flex items-center gap-2">
        {/* Search */}
        <div className="relative hidden md:flex items-center">
          <Search className="absolute left-2.5 w-3.5 h-3.5 text-muted-foreground pointer-events-none" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search jobs, skills…"
            className="h-8 pl-8 pr-3 text-sm bg-muted/50 border border-border rounded-md focus:outline-none focus:ring-1 focus:ring-primary/50 w-52 placeholder:text-muted-foreground"
          />
        </div>

        {/* Collect data */}
        <button
          onClick={() => collectMutation.mutate()}
          disabled={collectMutation.isPending}
          className="flex items-center gap-1.5 h-8 px-3 text-xs font-medium rounded-md bg-primary/10 text-primary hover:bg-primary/20 border border-primary/20 transition-colors disabled:opacity-50"
          title="Trigger manual data collection"
        >
          {collectMutation.isPending ? (
            <RefreshCw className="w-3.5 h-3.5 animate-spin" />
          ) : (
            <Play className="w-3.5 h-3.5" />
          )}
          <span className="hidden sm:inline">Collect</span>
        </button>

        {/* Theme toggle */}
        <button
          onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
          className="h-8 w-8 flex items-center justify-center rounded-md text-muted-foreground hover:text-foreground hover:bg-muted/50 transition-colors"
          aria-label="Toggle theme"
        >
          {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
        </button>
      </div>
    </header>
  )
}
