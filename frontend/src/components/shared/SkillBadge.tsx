/** SkillBadge — colored pill for a skill name */
import { cn } from '@/lib/utils'

const CATEGORY_STYLES: Record<string, string> = {
  language:     'bg-purple-500/10 text-purple-400 border-purple-500/20',
  database:     'bg-blue-500/10 text-blue-400 border-blue-500/20',
  cloud:        'bg-sky-500/10 text-sky-400 border-sky-500/20',
  ml_framework: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
  data_tool:    'bg-amber-500/10 text-amber-400 border-amber-500/20',
  concept:      'bg-pink-500/10 text-pink-400 border-pink-500/20',
}

interface Props {
  name:      string
  category?: string
  size?:     'sm' | 'md'
  onClick?:  () => void
}

export default function SkillBadge({ name, category, size = 'md', onClick }: Props) {
  const style = CATEGORY_STYLES[category ?? ''] ?? 'bg-muted text-muted-foreground border-border'
  return (
    <span
      onClick={onClick}
      className={cn(
        'inline-flex items-center border rounded-md font-mono font-medium transition-opacity',
        size === 'sm' ? 'text-xs px-1.5 py-0.5' : 'text-xs px-2 py-1',
        style,
        onClick && 'cursor-pointer hover:opacity-80'
      )}
    >
      {name}
    </span>
  )
}
