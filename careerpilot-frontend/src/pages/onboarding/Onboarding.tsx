import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { Button } from '@/components/ui'

const steps = [
  {
    title: 'Resume Intelligence',
    description: 'Upload your resume and our AI instantly analyzes every section. It identifies your skills, experience, education, and projects with precision. Get detailed insights about how recruiters and ATS systems perceive your resume.',
    gradient: 'from-ai-blue to-ai-blue-light',
  },
  {
    title: 'ATS Optimization',
    description: 'Understand how your resume performs against Applicant Tracking Systems. Our AI compares your resume with job descriptions, calculates compatibility scores, identifies missing keywords, and provides actionable recommendations to improve your ranking.',
    gradient: 'from-emerald to-ai-blue',
  },
  {
    title: 'AI Mock Interviews',
    description: 'Practice with our intelligent interview simulator. Get personalized questions based on your resume and target role. Choose between text or voice responses, receive real-time feedback, and track your improvement over time.',
    gradient: 'from-amber to-ai-blue',
  },
  {
    title: 'Personalized Roadmaps',
    description: 'Close the skill gap with custom learning paths. AI identifies your missing skills, recommends courses, projects, and certifications. Track your progress with an interactive timeline and become job-ready faster.',
    gradient: 'from-ai-blue to-emerald',
  },
]

function StepIllustration({ step }: { step: number }) {
  const icons = [
    <svg key="0" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
      <path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/><line x1="16" x2="8" y1="13" y2="13"/><line x1="16" x2="8" y1="17" y2="17"/>
    </svg>,
    <svg key="1" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>
    </svg>,
    <svg key="2" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
    </svg>,
    <svg key="3" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
      <path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/>
    </svg>,
  ]

  return (
    <motion.div
      initial={{ scale: 0.8, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      className="relative"
    >
      <div className="w-32 h-32 rounded-[2rem] bg-gradient-to-br from-ai-blue/10 to-ai-blue-light/10 backdrop-blur-xl border border-ai-blue/10 flex items-center justify-center text-ai-blue">
        {icons[step]}
      </div>
      <motion.div
        className="absolute -inset-4 rounded-[3rem] border border-ai-blue/5"
        animate={{ rotate: [0, 360] }}
        transition={{ duration: 20, repeat: Infinity, ease: 'linear' }}
      />
    </motion.div>
  )
}

export function Onboarding() {
  const navigate = useNavigate()
  const [step, setStep] = useState(0)

  const handleNext = () => {
    if (step < steps.length - 1) {
      setStep((prev) => prev + 1)
    } else {
      navigate('/auth/login')
    }
  }

  const handleSkip = () => {
    navigate('/auth/login')
  }

  return (
    <div className="min-h-screen bg-charcoal flex items-center justify-center p-8">
      <div className="w-full max-w-2xl">
        <AnimatePresence mode="wait">
          <motion.div
            key={step}
            initial={{ opacity: 0, x: 50 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -50 }}
            transition={{ duration: 0.4, ease: 'easeInOut' }}
            className="text-center"
          >
            <div className="flex justify-center mb-10">
              <StepIllustration step={step} />
            </div>

            <h2 className="text-3xl md:text-4xl font-bold text-white mb-4 tracking-tight">
              {steps[step].title}
            </h2>
            <p className="text-white/50 text-base md:text-lg max-w-lg mx-auto leading-relaxed mb-12">
              {steps[step].description}
            </p>
          </motion.div>
        </AnimatePresence>

        <div className="flex items-center justify-between max-w-sm mx-auto">
          <div className="flex items-center gap-2">
            {steps.map((_, i) => (
              <motion.div
                key={i}
                className={`h-1.5 rounded-full transition-all duration-300 ${i === step ? 'w-8 bg-ai-blue' : i < step ? 'w-2 bg-ai-blue/40' : 'w-2 bg-white/20'}`}
              />
            ))}
          </div>

          <div className="flex items-center gap-3">
            <Button variant="secondary" onClick={handleSkip}>
              Skip
            </Button>
            <Button onClick={handleNext}>
              {step === steps.length - 1 ? 'Get Started' : 'Continue'}
            </Button>
          </div>
        </div>
      </div>
    </div>
  )
}
