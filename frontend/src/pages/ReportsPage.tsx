import { useQuery } from '@tanstack/react-query'
import { FileText, Download, Calendar } from 'lucide-react'
import { fetchReports } from '@/lib/api'
import PageHeader from '@/components/shared/PageHeader'
import EmptyState from '@/components/shared/EmptyState'
import { timeAgo } from '@/lib/utils'

export default function ReportsPage() {
  const { data: reports = [], isLoading } = useQuery({ queryKey: ['reports'], queryFn: fetchReports })

  return (
    <div className="space-y-6">
      <PageHeader title="Reports Center" subtitle="Auto-generated market summaries and weekly insights" />
      {isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {Array.from({ length: 4 }).map((_, i) => <div key={i} className="skeleton h-28 rounded-xl" />)}
        </div>
      ) : reports.length === 0 ? (
        <EmptyState icon={FileText} title="No reports yet" message="Reports are generated automatically after each collection run." />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {reports.map((r) => (
            <div key={r.id} className="rounded-xl border border-border bg-card p-5 hover:border-border/80 transition-colors">
              <div className="flex items-start justify-between mb-3">
                <div className="w-9 h-9 rounded-lg bg-primary/10 flex items-center justify-center">
                  <FileText className="w-4 h-4 text-primary" />
                </div>
                <button className="text-muted-foreground hover:text-foreground transition-colors">
                  <Download className="w-4 h-4" />
                </button>
              </div>
              <p className="text-sm font-medium text-foreground mb-1">{r.title}</p>
              <p className="text-xs text-muted-foreground capitalize mb-2">{r.type.replace(/_/g, ' ')}</p>
              <div className="flex items-center gap-1 text-xs text-muted-foreground">
                <Calendar className="w-3 h-3" />
                {timeAgo(r.generated_at)}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
