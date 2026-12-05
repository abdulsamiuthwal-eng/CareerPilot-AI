import { forwardRef } from 'react'
import { motion } from 'framer-motion'
import { cn } from '@/lib/utils'

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'ghost' | 'outline' | 'danger' | 'success'
  size?: 'sm' | 'md' | 'lg' | 'xl'
  loading?: boolean
  icon?: React.ReactNode
}

const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = 'primary', size = 'md', loading, icon, children, disabled, ...props }, ref) => {
    const baseStyles = 'inline-flex items-center justify-center font-medium rounded-lg transition-all duration-200 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ai-blue disabled:opacity-50 disabled:pointer-events-none'

    const variants = {
      primary: 'bg-ai-blue text-white hover:bg-ai-blue-dark shadow-sm active:scale-[0.98]',
      secondary: 'bg-soft-ivory text-charcoal hover:bg-surface-secondary border border-border/50 shadow-sm active:scale-[0.98]',
      ghost: 'text-text-secondary hover:text-charcoal hover:bg-surface-secondary/50',
      outline: 'border border-border/50 text-text-primary hover:bg-surface-secondary/50 active:scale-[0.98]',
      danger: 'bg-crimson text-white hover:bg-crimson-dark shadow-sm active:scale-[0.98]',
      success: 'bg-emerald text-white hover:bg-emerald-dark shadow-sm active:scale-[0.98]',
    }

    const sizes = {
      sm: 'h-8 px-3 text-xs gap-1.5',
      md: 'h-10 px-4 text-sm gap-2',
      lg: 'h-12 px-6 text-base gap-2.5',
      xl: 'h-14 px-8 text-lg gap-3',
    }

    return (
      <motion.button
        ref={ref}
        whileTap={{ scale: disabled ? 1 : 0.98 }}
        className={cn(baseStyles, variants[variant], sizes[size], className)}
        disabled={disabled || loading}
        {...(props as any)}
      >
        {loading ? (
          <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
          </svg>
        ) : icon ? (
          <span className="shrink-0">{icon}</span>
        ) : null}
        {children}
      </motion.button>
    )
  }
)
Button.displayName = 'Button'

export { Button }
