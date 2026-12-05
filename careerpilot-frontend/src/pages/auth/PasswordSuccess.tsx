import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Button } from '@/components/ui'

export function PasswordSuccess() {
  const navigate = useNavigate()

  return (
    <div className="min-h-screen bg-charcoal relative overflow-hidden flex items-center justify-center">
      <div className="absolute inset-0">
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-96 h-96 bg-emerald/5 rounded-full blur-[100px]" />
      </div>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="relative z-10 text-center max-w-sm mx-auto px-6"
      >
        <motion.div
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          transition={{ type: 'spring', damping: 15, delay: 0.2 }}
          className="w-20 h-20 rounded-2xl bg-emerald/10 border border-emerald/20 flex items-center justify-center mx-auto mb-6"
        >
          <motion.svg
            initial={{ pathLength: 0 }}
            animate={{ pathLength: 1 }}
            transition={{ duration: 0.5, delay: 0.5 }}
            width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#10B981" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"
          >
            <polyline points="20 6 9 17 4 12" />
          </motion.svg>
        </motion.div>

        <h1 className="text-3xl font-bold text-white mb-2">Password reset</h1>
        <p className="text-white/40 mb-8">Your password has been successfully reset</p>

        <Button onClick={() => navigate('/auth/login')} className="w-full h-12 text-base">
          Back to Sign In
        </Button>
      </motion.div>
    </div>
  )
}
