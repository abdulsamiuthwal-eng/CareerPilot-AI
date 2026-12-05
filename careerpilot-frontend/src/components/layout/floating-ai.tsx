import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { cn } from '@/lib/utils'

export function FloatingAI() {
  const [isOpen, setIsOpen] = useState(false)
  const [message, setMessage] = useState('')

  return (
    <>
      <motion.button
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
        onClick={() => setIsOpen(true)}
        className="fixed bottom-6 right-6 z-50 w-14 h-14 rounded-2xl bg-gradient-to-br from-ai-blue to-ai-blue-light shadow-lg shadow-ai-blue/20 flex items-center justify-center group"
      >
        <motion.div
          animate={{ rotate: [0, 10, -10, 0] }}
          transition={{ duration: 3, repeat: Infinity, ease: 'easeInOut' }}
        >
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/><path d="M15 2v2"/><path d="M9 2v2"/>
          </svg>
        </motion.div>
        <motion.div
          animate={{ scale: [1, 1.2, 1] }}
          transition={{ duration: 2, repeat: Infinity }}
          className="absolute -top-0.5 -right-0.5 w-3 h-3 bg-emerald rounded-full border-2 border-charcoal"
        />
      </motion.button>

      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, scale: 0.9, y: 20, x: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0, x: 0 }}
            exit={{ opacity: 0, scale: 0.9, y: 20, x: 20 }}
            transition={{ type: 'spring', damping: 20, stiffness: 300 }}
            className="fixed bottom-24 right-6 z-50 w-[380px] h-[560px] bg-soft-ivory rounded-2xl shadow-modal border border-border/50 flex flex-col overflow-hidden"
          >
            <div className="flex items-center justify-between p-4 border-b border-border/50">
              <div className="flex items-center gap-3">
                <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-ai-blue to-ai-blue-light flex items-center justify-center">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/><path d="M15 2v2"/><path d="M9 2v2"/>
                  </svg>
                </div>
                <div>
                  <h3 className="text-sm font-semibold text-charcoal">AI Career Coach</h3>
                  <p className="text-[10px] text-emerald font-medium flex items-center gap-1">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald" />
                    Online
                  </p>
                </div>
              </div>
              <button
                onClick={() => setIsOpen(false)}
                className="h-8 w-8 rounded-lg hover:bg-surface-secondary flex items-center justify-center text-text-secondary transition-colors"
              >
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M18 6 6 18"/><path d="m6 6 12 12"/>
                </svg>
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              <div className="flex gap-3">
                <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-ai-blue to-ai-blue-light flex items-center justify-center shrink-0 mt-1">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                    <rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/>
                  </svg>
                </div>
                <div className="bg-surface-secondary rounded-2xl rounded-tl-sm px-4 py-3 max-w-[85%]">
                  <p className="text-sm text-charcoal">Hi! I'm your AI Career Coach. How can I help you today? You can ask me about resume optimization, interview prep, career advice, or learning paths.</p>
                </div>
              </div>

              <div className="flex gap-3 justify-end">
                <div className="bg-ai-blue/10 rounded-2xl rounded-tr-sm px-4 py-3 max-w-[85%]">
                  <p className="text-sm text-charcoal">Help me improve my resume for a Senior Frontend role</p>
                </div>
                <div className="w-7 h-7 rounded-full bg-gradient-to-br from-ai-blue to-ai-blue-light flex items-center justify-center shrink-0 mt-1">
                  <span className="text-[9px] font-bold text-white">JD</span>
                </div>
              </div>

              <div className="flex gap-3">
                <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-ai-blue to-ai-blue-light flex items-center justify-center shrink-0 mt-1">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                    <rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/>
                  </svg>
                </div>
                <div className="bg-surface-secondary rounded-2xl rounded-tl-sm px-4 py-3 max-w-[85%]">
                  <div className="flex gap-1">
                    <motion.span animate={{ opacity: [0, 1, 1] }} transition={{ duration: 0.5, repeat: Infinity }} className="w-2 h-2 bg-ai-blue rounded-full" />
                    <motion.span animate={{ opacity: [0, 0, 1] }} transition={{ duration: 0.5, repeat: Infinity, delay: 0.2 }} className="w-2 h-2 bg-ai-blue rounded-full" />
                    <motion.span animate={{ opacity: [0, 0, 1] }} transition={{ duration: 0.5, repeat: Infinity, delay: 0.4 }} className="w-2 h-2 bg-ai-blue rounded-full" />
                  </div>
                </div>
              </div>
            </div>

            <div className="p-4 border-t border-border/50">
              <div className="flex items-center gap-2 bg-surface-secondary rounded-xl px-4 py-2.5">
                <input
                  type="text"
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  placeholder="Ask me anything..."
                  className="flex-1 bg-transparent text-sm text-charcoal placeholder:text-text-tertiary outline-none"
                />
                <button className="w-8 h-8 rounded-lg bg-ai-blue flex items-center justify-center text-white shrink-0 hover:bg-ai-blue-dark transition-colors">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <line x1="12" x2="12" y1="2" y2="22"/><polyline points="19 15 12 22 5 15"/>
                  </svg>
                </button>
                <button className="text-text-tertiary hover:text-text-secondary transition-colors">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <rect width="8" height="14" x="8" y="2" rx="4"/><line x1="12" x2="12" y1="18" y2="22"/><line x1="8" x2="16" y1="22" y2="22"/>
                  </svg>
                </button>
              </div>
              <p className="text-[10px] text-text-tertiary text-center mt-2">AI may make mistakes. Verify important information.</p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  )
}
