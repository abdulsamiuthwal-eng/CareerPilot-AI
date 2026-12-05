import React from 'react'
import { motion, type HTMLMotionProps } from 'framer-motion'
import { cn } from '@/lib/utils'

interface GlassButtonProps extends Omit<HTMLMotionProps<'button'>, 'children'> {
  children: React.ReactNode
  variant?: 'primary' | 'secondary' | 'outline' | 'danger' | 'ghost'
  size?: 'sm' | 'md' | 'lg'
  icon?: React.ReactNode
  isLoading?: boolean
  className?: string
}

export function GlassButton({
  children,
  variant = 'primary',
  size = 'md',
  icon,
  isLoading = false,
  className,
  disabled,
  ...props
}: GlassButtonProps) {
  const variantClasses = {
    primary:
      'bg-gradient-to-r from-ai-blue to-ai-blue-dark text-white shadow-lg shadow-ai-blue/25 hover:shadow-ai-blue/40 border border-white/20',
    secondary:
      'bg-white/10 text-white backdrop-blur-md hover:bg-white/15 border border-white/10 hover:border-white/20',
    outline:
      'bg-transparent text-white/90 border border-white/20 hover:border-ai-blue hover:text-ai-blue hover:bg-ai-blue/10 backdrop-blur-sm',
    danger:
      'bg-gradient-to-r from-crimson to-crimson-dark text-white shadow-lg shadow-crimson/25 hover:shadow-crimson/40 border border-white/10',
    ghost:
      'bg-transparent text-white/70 hover:text-white hover:bg-white/5 border border-transparent',
  }

  const sizeClasses = {
    sm: 'px-3 py-1.5 text-xs rounded-lg gap-1.5 min-h-[32px]',
    md: 'px-4 py-2 text-sm rounded-xl gap-2 min-h-[40px]',
    lg: 'px-6 py-3 text-base rounded-xl gap-2.5 min-h-[48px]',
  }

  return (
    <motion.button
      whileHover={!disabled && !isLoading ? { scale: 1.02 } : undefined}
      whileTap={!disabled && !isLoading ? { scale: 0.98 } : undefined}
      disabled={disabled || isLoading}
      className={cn(
        'relative inline-flex items-center justify-center font-medium transition-all duration-200 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed whitespace-nowrap shrink-0',
        variantClasses[variant],
        sizeClasses[size],
        className
      )}
      {...props}
    >
      {isLoading ? (
        <svg className="animate-spin h-4 w-4 text-current" fill="none" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
        </svg>
      ) : icon ? (
        <span className="shrink-0">{icon}</span>
      ) : null}
      <span>{children}</span>
    </motion.button>
  )
}
