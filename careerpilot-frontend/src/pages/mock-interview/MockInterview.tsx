import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { GlassCard } from '@/components/ui/glass-card'
import { GlassButton } from '@/components/ui/glass-button'
import { cn } from '@/lib/utils'
import toast from 'react-hot-toast'

interface Question {
  id: number
  text: string
  category: string
  difficulty: string
}

const sampleQuestions: Question[] = [
  { id: 1, text: 'How do you optimize state management and re-render cycles in high-throughput React 19 applications?', category: 'Technical Architecture', difficulty: 'Hard' },
  { id: 2, text: 'Describe a scenario where a production database migration failed. How did you diagnose and roll back?', category: 'System Reliability', difficulty: 'Hard' },
  { id: 3, text: 'How do you structure microservices communication between FastAPI endpoints and background worker tasks?', category: 'Backend Design', difficulty: 'Medium' },
  { id: 4, text: 'Tell me about a time you had a technical disagreement with a team lead regarding technology stack choice.', category: 'Behavioral & Leadership', difficulty: 'Medium' },
]

export function MockInterviewPage() {
  const [step, setStep] = useState<'setup' | 'live' | 'completed'>('setup')
  const [selectedRole, setSelectedRole] = useState('Senior Full Stack Engineer')
  const [currentQIndex, setCurrentQIndex] = useState(0)
  const [userAnswer, setUserAnswer] = useState('')
  const [isEvaluating, setIsEvaluating] = useState(false)
  const [scoreHistory, setScoreHistory] = useState<{ questionId: number; score: number; feedback: string }[]>([])

  const handleStartInterview = () => {
    setStep('live')
    setCurrentQIndex(0)
    setUserAnswer('')
    setScoreHistory([])
    toast.success('AI Mock Interview started! Speak or type your answer.')
  }

  const handleSubmitAnswer = () => {
    if (!userAnswer.trim()) {
      toast.error('Please enter an answer before submitting')
      return
    }
    setIsEvaluating(true)
    setTimeout(() => {
      setIsEvaluating(false)
      const mockScore = Math.floor(Math.random() * 15) + 82
      setScoreHistory([
        ...scoreHistory,
        {
          questionId: sampleQuestions[currentQIndex].id,
          score: mockScore,
          feedback: `Great technical depth! Highlighted key architectural trade-offs effectively. Score: ${mockScore}/100`,
        },
      ])
      toast.success(`Answer scored: ${mockScore}/100!`)

      if (currentQIndex < sampleQuestions.length - 1) {
        setCurrentQIndex(currentQIndex + 1)
        setUserAnswer('')
      } else {
        setStep('completed')
      }
    }, 1200)
  }

  return (
    <div className="space-y-8 pb-12">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white tracking-tight flex items-center gap-2">
            AI Mock Interview Simulator <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-purple-500/20 text-purple-400 border border-purple-500/30">Live Evaluation</span>
          </h1>
          <p className="text-sm text-white/60 mt-1">Practice role-specific technical and behavioral questions with instant AI feedback</p>
        </div>

        {step === 'live' && (
          <div className="btn-flex-group">
            <GlassButton
              variant="danger"
              size="md"
              onClick={() => setStep('setup')}
            >
              End Interview Session
            </GlassButton>
          </div>
        )}
      </div>

      {/* Step 1: Setup */}
      {step === 'setup' && (
        <GlassCard padding="lg" glowColor="purple" className="max-w-2xl mx-auto space-y-6">
          <h2 className="text-lg font-bold text-white tracking-tight border-b border-white/[0.08] pb-3">
            Configure Interview Session
          </h2>

          <div className="space-y-4">
            <div>
              <label className="block text-xs font-bold text-white/50 uppercase mb-1">Target Job Role</label>
              <select
                value={selectedRole}
                onChange={(e) => setSelectedRole(e.target.value)}
                className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
              >
                <option value="Senior Full Stack Engineer">Senior Full Stack Engineer</option>
                <option value="AI / ML Engineer">AI / ML Systems Engineer</option>
                <option value="Staff Frontend Developer">Staff Frontend Developer</option>
                <option value="Engineering Manager">Engineering Manager</option>
              </select>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div className="p-3 rounded-xl bg-white/[0.02] border border-white/[0.06] text-center">
                <p className="text-[10px] text-white/40 font-bold uppercase">Questions</p>
                <p className="text-base font-bold text-white mt-0.5">4 Questions</p>
              </div>
              <div className="p-3 rounded-xl bg-white/[0.02] border border-white/[0.06] text-center">
                <p className="text-[10px] text-white/40 font-bold uppercase">Difficulty</p>
                <p className="text-base font-bold text-purple-400 mt-0.5">Adaptive Hard</p>
              </div>
            </div>

            <div className="pt-2">
              <GlassButton
                variant="primary"
                size="lg"
                className="w-full"
                onClick={handleStartInterview}
              >
                Start AI Mock Interview Session →
              </GlassButton>
            </div>
          </div>
        </GlassCard>
      )}

      {/* Step 2: Live Question & Answer */}
      {step === 'live' && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Active Question Box (7 Cols) */}
          <div className="lg:col-span-7 space-y-6">
            <GlassCard padding="lg" glowColor="blue" className="space-y-4">
              <div className="flex items-center justify-between border-b border-white/[0.08] pb-3">
                <span className="text-xs font-bold text-ai-blue uppercase tracking-widest">
                  Question {currentQIndex + 1} of {sampleQuestions.length}
                </span>
                <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-purple-500/10 text-purple-400 border border-purple-500/20">
                  {sampleQuestions[currentQIndex].category}
                </span>
              </div>

              <h3 className="text-lg font-bold text-white leading-relaxed">
                "{sampleQuestions[currentQIndex].text}"
              </h3>

              <div className="pt-2 space-y-3">
                <label className="block text-xs font-bold text-white/50 uppercase">Your Response</label>
                <textarea
                  value={userAnswer}
                  onChange={(e) => setUserAnswer(e.target.value)}
                  placeholder="Type your structured answer here (include technical trade-offs, architecture decisions, or STAR method experience)..."
                  rows={8}
                  className="w-full p-3.5 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white placeholder-white/40 focus:outline-none focus:border-ai-blue resize-none"
                />

                <div className="flex items-center justify-between pt-2">
                  <span className="text-[11px] text-white/40">{userAnswer.length} characters</span>
                  <GlassButton
                    variant="primary"
                    size="md"
                    isLoading={isEvaluating}
                    onClick={handleSubmitAnswer}
                  >
                    Submit Response & Next →
                  </GlassButton>
                </div>
              </div>
            </GlassCard>
          </div>

          {/* Real-time AI Evaluation Log (5 Cols) */}
          <div className="lg:col-span-5 space-y-4">
            <GlassCard padding="md" className="space-y-3">
              <h3 className="text-xs font-bold text-white uppercase tracking-wider border-b border-white/[0.08] pb-2">
                Session Progress & Feedback
              </h3>

              {scoreHistory.length === 0 ? (
                <p className="text-xs text-white/40 italic py-4 text-center">
                  Submit your response to Question 1 to view real-time AI scoring and feedback.
                </p>
              ) : (
                <div className="space-y-3">
                  {scoreHistory.map((item, idx) => (
                    <div key={idx} className="p-3 rounded-xl bg-white/[0.02] border border-white/[0.06] space-y-1">
                      <div className="flex items-center justify-between text-xs font-bold text-white">
                        <span>Q{idx + 1} Score</span>
                        <span className="text-emerald-400">{item.score}/100</span>
                      </div>
                      <p className="text-[11px] text-white/70">{item.feedback}</p>
                    </div>
                  ))}
                </div>
              )}
            </GlassCard>
          </div>
        </div>
      )}

      {/* Step 3: Completed Report */}
      {step === 'completed' && (
        <GlassCard padding="lg" glowColor="emerald" className="max-w-2xl mx-auto space-y-6 text-center">
          <div className="w-16 h-16 rounded-full bg-emerald-500/20 text-emerald-400 flex items-center justify-center mx-auto border border-emerald-500/30">
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="20 6 9 17 4 12"/></svg>
          </div>

          <div className="space-y-2">
            <h2 className="text-2xl font-extrabold text-white">Interview Completed!</h2>
            <p className="text-xs text-white/60">Overall Readiness Score based on your responses</p>
            <p className="text-4xl font-extrabold text-emerald-400 pt-2">87 / 100</p>
          </div>

          <div className="btn-flex-group justify-center pt-4">
            <GlassButton variant="secondary" size="md" onClick={() => setStep('setup')}>
              Practice Another Role
            </GlassButton>
            <GlassButton variant="primary" size="md" onClick={() => toast.success('Report saved to Documents!')}>
              Save Performance Report
            </GlassButton>
          </div>
        </GlassCard>
      )}
    </div>
  )
}
