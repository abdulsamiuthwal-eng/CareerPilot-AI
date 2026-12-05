import { motion } from 'framer-motion'
import { Button } from '@/components/ui'

interface EmptyStateProps {
  title: string
  description?: string
  icon?: React.ReactNode
  action?: { label: string; onClick: () => void }
}

export function EmptyState({ title, description, icon, action }: EmptyStateProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="flex flex-col items-center justify-center py-16 px-8 text-center"
    >
      {icon ? (
        <div className="w-16 h-16 rounded-2xl bg-surface-secondary flex items-center justify-center mb-4 text-text-tertiary">
          {icon}
        </div>
      ) : (
        <div className="w-16 h-16 rounded-2xl bg-surface-secondary flex items-center justify-center mb-4">
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#9CA0A4" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>
          </svg>
        </div>
      )}
      <h3 className="text-lg font-semibold text-charcoal mb-1">{title}</h3>
      {description && <p className="text-sm text-text-tertiary max-w-sm mb-6">{description}</p>}
      {action && <Button onClick={action.onClick}>{action.label}</Button>}
    </motion.div>
  )
}
