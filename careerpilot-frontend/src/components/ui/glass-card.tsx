import React from 'react'
import { motion, type HTMLMotionProps } from 'framer-motion'
import { cn } from '@/lib/utils'

interface GlassCardProps extends HTMLMotionProps<'div'> {
  children: React.ReactNode
  className?: string
  hoverEffect?: boolean
  glowColor?: 'blue' | 'emerald' | 'amber' | 'purple' | 'none'
  padding?: 'none' | 'sm' | 'md' | 'lg'
}

export function GlassCard({
  children,
  className,
  hoverEffect = true,
  glowColor = 'none',
  padding = 'md',
  ...props
}: GlassCardProps) {
  const glowClasses = {
    none: '',
    blue: 'hover:shadow-[0_0_30px_rgba(79,142,247,0.2)] hover:border-ai-blue/30',
    emerald: 'hover:shadow-[0_0_30px_rgba(16,185,129,0.2)] hover:border-emerald-500/30',
    amber: 'hover:shadow-[0_0_30px_rgba(245,158,11,0.2)] hover:border-amber-500/30',
    purple: 'hover:shadow-[0_0_30px_rgba(139,92,246,0.2)] hover:border-purple-500/30',
  }

  const paddingClasses = {
    none: 'p-0',
    sm: 'p-4',
    md: 'p-6',
    lg: 'p-8',
  }

  return (
    <motion.div
      whileHover={hoverEffect ? { y: -2 } : undefined}
      transition={{ duration: 0.2, ease: 'easeOut' }}
      className={cn(
        'relative rounded-2xl bg-white/[0.03] backdrop-blur-xl border border-white/[0.08] shadow-xl overflow-hidden',
        hoverEffect && 'transition-all duration-300',
        glowClasses[glowColor],
        paddingClasses[padding],
        className
      )}
      {...props}
    >
      <div className="absolute inset-0 bg-gradient-to-br from-white/[0.05] via-transparent to-transparent pointer-events-none" />
      <div className="relative z-10">{children}</div>
    </motion.div>
  )
}
