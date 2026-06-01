import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import AppLayout from '@/components/layout/AppLayout'
import DashboardPage      from '@/pages/DashboardPage'
import SkillsPage         from '@/pages/SkillsPage'
import SalaryPage         from '@/pages/SalaryPage'
import CompaniesPage      from '@/pages/CompaniesPage'
import GeographicPage     from '@/pages/GeographicPage'
import TrendsPage         from '@/pages/TrendsPage'
import ForecastPage       from '@/pages/ForecastPage'
import AdvisorPage        from '@/pages/AdvisorPage'
import ReportsPage        from '@/pages/ReportsPage'
import JobsPage           from '@/pages/JobsPage'

export default function App() {
  return (
    <BrowserRouter>
      <Toaster
        position="top-right"
        toastOptions={{
          style: {
            background: 'hsl(var(--card))',
            color: 'hsl(var(--foreground))',
            border: '1px solid hsl(var(--border))',
          },
        }}
      />
      <Routes>
        <Route element={<AppLayout />}>
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard"   element={<DashboardPage />} />
          <Route path="/jobs"        element={<JobsPage />} />
          <Route path="/skills"      element={<SkillsPage />} />
          <Route path="/salary"      element={<SalaryPage />} />
          <Route path="/companies"   element={<CompaniesPage />} />
          <Route path="/geographic"  element={<GeographicPage />} />
          <Route path="/trends"      element={<TrendsPage />} />
          <Route path="/forecast"    element={<ForecastPage />} />
          <Route path="/advisor"     element={<AdvisorPage />} />
          <Route path="/reports"     element={<ReportsPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
