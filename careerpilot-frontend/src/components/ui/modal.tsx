import { motion, AnimatePresence } from 'framer-motion'
import { X } from 'lucide-react'
import { cn } from '@/lib/utils'

interface ModalProps {
  open: boolean
  onClose: () => void
  title?: string
  description?: string
  className?: string
  children: React.ReactNode
  size?: 'sm' | 'md' | 'lg' | 'xl' | 'full'
}

function Modal({ open, onClose, title, description, className, children, size = 'md' }: ModalProps) {
  const sizes = {
    sm: 'max-w-sm',
    md: 'max-w-md',
    lg: 'max-w-lg',
    xl: 'max-w-xl',
    full: 'max-w-2xl',
  }

  return (
    <AnimatePresence>
      {open && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="absolute inset-0 bg-black/40 backdrop-blur-sm"
            onClick={onClose}
          />
          <motion.div
            initial={{ opacity: 0, scale: 0.95, y: 10 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: 10 }}
            transition={{ type: 'spring', damping: 25, stiffness: 300 }}
            className={cn(
              'relative w-full bg-soft-ivory rounded-2xl shadow-modal border border-border/50 p-6',
              sizes[size],
              className
            )}
          >
            {(title || description) && (
              <div className="mb-6">
                <div className="flex items-center justify-between">
                  <div>
                    {title && <h2 className="text-xl font-semibold text-charcoal">{title}</h2>}
                    {description && <p className="text-sm text-text-secondary mt-1">{description}</p>}
                  </div>
                  <button
                    onClick={onClose}
                    className="h-8 w-8 flex items-center justify-center rounded-lg hover:bg-surface-secondary transition-colors"
                  >
                    <X className="h-4 w-4 text-text-secondary" />
                  </button>
                </div>
              </div>
            )}
            {children}
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  )
}

export { Modal }
