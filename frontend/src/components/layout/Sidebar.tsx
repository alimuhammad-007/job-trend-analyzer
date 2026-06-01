/**
 * src/components/layout/Sidebar.tsx
 * ────────────────────────────────────
 * Dark, fixed-width sidebar with icon + label navigation.
 * Collapses to icon-only on narrow viewports.
 */

import { NavLink, useLocation } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import {
  LayoutDashboard, Briefcase, Zap, DollarSign,
  Building2, Globe, TrendingUp, BarChart3,
  Brain, FileText, ChevronLeft, Activity,
} from 'lucide-react'
import { useAppStore } from '@/stores/useAppStore'
import { cn } from '@/lib/utils'

const NAV_ITEMS = [
  { label: 'Dashboard',   path: '/dashboard',  icon: LayoutDashboard },
  { label: 'Jobs',        path: '/jobs',        icon: Briefcase },
  { label: 'Skills',      path: '/skills',      icon: Zap },
  { label: 'Salary',      path: '/salary',      icon: DollarSign },
  { label: 'Companies',   path: '/companies',   icon: Building2 },
  { label: 'Geographic',  path: '/geographic',  icon: Globe },
  { label: 'Trends',      path: '/trends',      icon: TrendingUp },
  { label: 'Forecast',    path: '/forecast',    icon: BarChart3 },
  { label: 'AI Advisor',  path: '/advisor',     icon: Brain },
  { label: 'Reports',     path: '/reports',     icon: FileText },
]

export default function Sidebar() {
  const { sidebarOpen, toggleSidebar } = useAppStore()

  return (
    <motion.aside
      animate={{ width: sidebarOpen ? 220 : 64 }}
      transition={{ duration: 0.2, ease: 'easeInOut' }}
      className="relative flex-shrink-0 flex flex-col h-full bg-background-secondary border-r border-border overflow-hidden z-20"
    >
      {/* Logo */}
      <div className="flex items-center gap-3 px-4 py-5 border-b border-border">
        <div className="flex-shrink-0 w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
          <Activity className="w-4 h-4 text-white" />
        </div>
        <AnimatePresence>
          {sidebarOpen && (
            <motion.span
              initial={{ opacity: 0, x: -8 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -8 }}
              transition={{ duration: 0.15 }}
              className="font-semibold text-sm text-foreground whitespace-nowrap"
            >
              Job Trends
            </motion.span>
          )}
        </AnimatePresence>
      </div>

      {/* Navigation */}
      <nav className="flex-1 py-4 overflow-y-auto overflow-x-hidden">
        <ul className="space-y-0.5 px-2">
          {NAV_ITEMS.map(({ label, path, icon: Icon }) => (
            <li key={path}>
              <NavLink
                to={path}
                className={({ isActive }) =>
                  cn(
                    'flex items-center gap-3 px-3 py-2.5 rounded-md text-sm transition-colors duration-150',
                    isActive ? 'nav-item-active' : 'nav-item'
                  )
                }
              >
                <Icon className="flex-shrink-0 w-4 h-4" />
                <AnimatePresence>
                  {sidebarOpen && (
                    <motion.span
                      initial={{ opacity: 0, x: -6 }}
                      animate={{ opacity: 1, x: 0 }}
                      exit={{ opacity: 0 }}
                      transition={{ duration: 0.12 }}
                      className="whitespace-nowrap"
                    >
                      {label}
                    </motion.span>
                  )}
                </AnimatePresence>
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>

      {/* Collapse toggle */}
      <button
        onClick={toggleSidebar}
        className="flex items-center justify-center w-full py-4 border-t border-border text-muted-foreground hover:text-foreground transition-colors"
        aria-label={sidebarOpen ? 'Collapse sidebar' : 'Expand sidebar'}
      >
        <motion.div animate={{ rotate: sidebarOpen ? 0 : 180 }} transition={{ duration: 0.2 }}>
          <ChevronLeft className="w-4 h-4" />
        </motion.div>
      </button>
    </motion.aside>
  )
}
