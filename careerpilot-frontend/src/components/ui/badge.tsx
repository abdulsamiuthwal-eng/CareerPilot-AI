import { cn } from '@/lib/utils'

interface BadgeProps {
  variant?: 'default' | 'success' | 'warning' | 'danger' | 'info' | 'premium'
  size?: 'sm' | 'md'
  className?: string
  children: React.ReactNode
}

function Badge({ variant = 'default', size = 'sm', className, children }: BadgeProps) {
  const variants = {
    default: 'bg-surface-secondary text-text-secondary',
    success: 'bg-emerald/10 text-emerald',
    warning: 'bg-amber/10 text-amber-dark',
    danger: 'bg-crimson/10 text-crimson',
    info: 'bg-ai-blue/10 text-ai-blue',
    premium: 'bg-gradient-to-r from-ai-blue/10 to-ai-blue-light/10 text-ai-blue',
  }

  const sizes = {
    sm: 'px-2.5 py-0.5 text-xs',
    md: 'px-3 py-1 text-sm',
  }

  return (
    <span className={cn('inline-flex items-center font-medium rounded-full', variants[variant], sizes[size], className)}>
      {children}
    </span>
  )
}

export { Badge }
