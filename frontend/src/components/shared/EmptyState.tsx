/** EmptyState — shown when a data fetch returns zero results */
import { type LucideIcon, Inbox } from 'lucide-react'

interface Props {
  icon?:    LucideIcon
  title:    string
  message?: string
  action?:  React.ReactNode
}

export default function EmptyState({ icon: Icon = Inbox, title, message, action }: Props) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center">
      <div className="w-12 h-12 rounded-xl bg-muted flex items-center justify-center mb-4">
        <Icon className="w-6 h-6 text-muted-foreground" />
      </div>
      <h3 className="text-sm font-medium text-foreground mb-1">{title}</h3>
      {message && <p className="text-sm text-muted-foreground max-w-xs">{message}</p>}
      {action && <div className="mt-4">{action}</div>}
    </div>
  )
}
