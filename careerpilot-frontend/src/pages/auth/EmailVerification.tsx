import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Button } from '@/components/ui'

export function EmailVerification() {
  const navigate = useNavigate()

  return (
    <div className="min-h-screen bg-charcoal relative overflow-hidden flex items-center justify-center">
      <div className="absolute inset-0">
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-96 h-96 bg-ai-blue/5 rounded-full blur-[100px]" />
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
          className="w-20 h-20 rounded-2xl bg-ai-blue/10 border border-ai-blue/20 flex items-center justify-center mx-auto mb-6"
        >
          <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#4F8EF7" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>
          </svg>
        </motion.div>

        <h1 className="text-3xl font-bold text-white mb-2">Check your email</h1>
        <p className="text-white/40 mb-2">We sent a verification link to</p>
        <p className="text-white font-medium mb-8">john@email.com</p>

        <Button onClick={() => navigate('/auth/otp')} className="w-full h-12 text-base mb-3">
          Enter OTP Code
        </Button>

        <p className="text-sm text-white/30">
          Didn't receive the email?{' '}
          <button type="button" className="text-ai-blue hover:text-ai-blue-light transition-colors font-medium">
            Resend
          </button>
        </p>
      </motion.div>
    </div>
  )
}
