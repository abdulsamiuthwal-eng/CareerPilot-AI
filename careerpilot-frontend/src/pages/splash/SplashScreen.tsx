import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'

const slides = [
  {
    title: 'CareerPilot AI',
    subtitle: 'Intelligent Career Development',
    description: 'AI-powered platform for resume optimization, interview preparation, and career growth',
    gradient: 'from-ai-blue to-ai-blue-light',
  },
  {
    title: 'Resume Intelligence',
    subtitle: 'ATS-Optimized Resumes',
    description: 'Advanced AI analyzes your resume against job descriptions to maximize your interview chances',
    gradient: 'from-emerald to-ai-blue',
  },
  {
    title: 'AI Interview Coach',
    subtitle: 'Practice Makes Perfect',
    description: 'Realistic mock interviews with real-time feedback, voice analysis, and personalized improvement tips',
    gradient: 'from-ai-blue to-emerald',
  },
]

const particles = Array.from({ length: 30 }, (_, i) => ({
  id: i,
  x: Math.random() * 100,
  y: Math.random() * 100,
  size: Math.random() * 3 + 1,
  duration: Math.random() * 3 + 2,
  delay: Math.random() * 2,
}))

function NeuralParticle({ x, y, size, duration, delay }: { x: number; y: number; size: number; duration: number; delay: number }) {
  return (
    <motion.div
      className="absolute rounded-full bg-ai-blue/30"
      style={{ left: `${x}%`, top: `${y}%`, width: size, height: size }}
      animate={{
        opacity: [0, 0.8, 0],
        scale: [0, 1.5, 0],
      }}
      transition={{
        duration,
        repeat: Infinity,
        delay,
        ease: 'easeInOut',
      }}
    />
  )
}

function NeuralConnection() {
  return (
    <svg className="absolute inset-0 w-full h-full" style={{ opacity: 0.15 }}>
      <defs>
        <linearGradient id="lineGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#4F8EF7" stopOpacity="0" />
          <stop offset="50%" stopColor="#4F8EF7" stopOpacity="0.5" />
          <stop offset="100%" stopColor="#4F8EF7" stopOpacity="0" />
        </linearGradient>
      </defs>
      {Array.from({ length: 15 }).map((_, i) => (
        <motion.line
          key={i}
          x1={`${Math.random() * 100}%`}
          y1={`${Math.random() * 100}%`}
          x2={`${Math.random() * 100}%`}
          y2={`${Math.random() * 100}%`}
          stroke="url(#lineGrad)"
          strokeWidth="1"
          initial={{ pathLength: 0, opacity: 0 }}
          animate={{ pathLength: 1, opacity: 1 }}
          transition={{ duration: 2, delay: i * 0.2, repeat: Infinity, repeatDelay: 3 }}
        />
      ))}
    </svg>
  )
}

function AIIcon() {
  return (
    <motion.div
      className="relative w-24 h-24"
      animate={{ rotate: [0, 360] }}
      transition={{ duration: 20, repeat: Infinity, ease: 'linear' }}
    >
      <div className="absolute inset-0 rounded-2xl bg-gradient-to-br from-ai-blue/20 to-ai-blue-light/20 backdrop-blur-xl border border-ai-blue/20" />
      <div className="absolute inset-2 rounded-xl bg-gradient-to-br from-ai-blue to-ai-blue-light flex items-center justify-center">
        <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M12 2a4 4 0 0 1 4 4c0 2-4 6-4 6s-4-4-4-6a4 4 0 0 1 4-4z"/><path d="M8 14h8"/><path d="M8 18h8"/><path d="M12 22v-6"/><path d="M2 22h20"/>
        </svg>
      </div>
      <motion.div
        className="absolute -inset-4 rounded-[2rem] border border-ai-blue/10"
        animate={{ rotate: [0, -360] }}
        transition={{ duration: 15, repeat: Infinity, ease: 'linear' }}
      />
    </motion.div>
  )
}

export function SplashScreen() {
  const navigate = useNavigate()
  const [currentSlide, setCurrentSlide] = useState(0)

  useEffect(() => {
    const timer = setInterval(() => {
      if (currentSlide < slides.length - 1) {
        setCurrentSlide((prev) => prev + 1)
      } else {
        navigate('/onboarding')
      }
    }, 3000)
    return () => clearInterval(timer)
  }, [currentSlide, navigate])

  return (
    <div className="min-h-screen bg-charcoal relative overflow-hidden flex items-center justify-center">
      <NeuralConnection />
      {particles.map((p) => (
        <NeuralParticle key={p.id} {...p} />
      ))}

      <div className="relative z-10 text-center max-w-2xl px-8">
        <motion.div
          initial={{ scale: 0.8, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          transition={{ duration: 0.8, ease: 'easeOut' }}
          className="flex justify-center mb-8"
        >
          <AIIcon />
        </motion.div>

        <AnimatePresence mode="wait">
          <motion.div
            key={currentSlide}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.5 }}
          >
            <h1 className="text-5xl md:text-7xl font-bold text-white mb-3 tracking-tight">
              {slides[currentSlide].title}
            </h1>
            <p className={`text-lg md:text-xl font-medium bg-gradient-to-r ${slides[currentSlide].gradient} bg-clip-text text-transparent mb-4`}>
              {slides[currentSlide].subtitle}
            </p>
            <p className="text-white/50 text-base max-w-lg mx-auto leading-relaxed">
              {slides[currentSlide].description}
            </p>
          </motion.div>
        </AnimatePresence>

        <div className="flex items-center justify-center gap-2 mt-12">
          {slides.map((_, i) => (
            <motion.div
              key={i}
              className={`h-1.5 rounded-full transition-all duration-300 ${i === currentSlide ? 'w-8 bg-ai-blue' : 'w-2 bg-white/20'}`}
              animate={i === currentSlide ? { width: 32 } : { width: 8 }}
            />
          ))}
        </div>

        <motion.p
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
          className="text-white/20 text-xs mt-8"
        >
          Powered by Advanced AI • RAG Technology • Neural Networks
        </motion.p>
      </div>
    </div>
  )
}
