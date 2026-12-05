import { motion } from 'framer-motion'
import { cn } from '@/lib/utils'

interface ProgressProps {
  value: number
  max?: number
  variant?: 'default' | 'success' | 'warning' | 'danger'
  size?: 'sm' | 'md' | 'lg'
  showLabel?: boolean
  className?: string
}

function Progress({ value, max = 100, variant = 'default', size = 'md', showLabel, className }: ProgressProps) {
  const percentage = Math.min((value / max) * 100, 100)

  const variants = {
    default: 'bg-ai-blue',
    success: 'bg-emerald',
    warning: 'bg-amber',
    danger: 'bg-crimson',
  }

  const sizes = {
    sm: 'h-1.5',
    md: 'h-2.5',
    lg: 'h-3.5',
  }

  return (
    <div className={cn('w-full', className)}>
      <div className="w-full bg-surface-secondary rounded-full overflow-hidden" style={{ height: sizes[size] === 'h-1.5' ? 6 : sizes[size] === 'h-2.5' ? 10 : 14 }}>
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${percentage}%` }}
          transition={{ duration: 1, ease: 'easeOut' }}
          className={cn('h-full rounded-full', variants[variant])}
        />
      </div>
      {showLabel && (
        <span className="text-xs text-text-secondary mt-1 block">{Math.round(percentage)}%</span>
      )}
    </div>
  )
}

export { Progress }
