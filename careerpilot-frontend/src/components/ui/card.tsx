import { motion } from 'framer-motion'
import { cn } from '@/lib/utils'

interface CardProps {
  className?: string
  children: React.ReactNode
  hover?: boolean
  glass?: boolean
  onClick?: () => void
}

function Card({ className, children, hover, glass, onClick }: CardProps) {
  const Component = onClick ? motion.button : motion.div

  return (
    <Component
      onClick={onClick}
      whileHover={hover ? { y: -2, transition: { duration: 0.2 } } : undefined}
      className={cn(
        'rounded-xl p-6 transition-all duration-300',
        glass
          ? 'bg-glass backdrop-blur-xl border border-glass-border'
          : 'bg-soft-ivory border border-border/50 shadow-card',
        hover && 'cursor-pointer hover:shadow-card-hover',
        className
      )}
    >
      {children}
    </Component>
  )
}

function CardHeader({ className, children }: { className?: string; children: React.ReactNode }) {
  return <div className={cn('flex items-center justify-between mb-4', className)}>{children}</div>
}

function CardTitle({ className, children }: { className?: string; children: React.ReactNode }) {
  return <h3 className={cn('text-lg font-semibold text-charcoal', className)}>{children}</h3>
}

function CardDescription({ className, children }: { className?: string; children: React.ReactNode }) {
  return <p className={cn('text-sm text-text-secondary', className)}>{children}</p>
}

function CardContent({ className, children }: { className?: string; children: React.ReactNode }) {
  return <div className={cn('', className)}>{children}</div>
}

export { Card, CardHeader, CardTitle, CardDescription, CardContent }
