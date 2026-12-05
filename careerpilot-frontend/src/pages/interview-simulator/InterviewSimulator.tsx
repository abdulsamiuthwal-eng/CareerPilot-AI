import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { GlassCard } from '@/components/ui/glass-card'
import { GlassButton } from '@/components/ui/glass-button'
import { cn } from '@/lib/utils'
import toast from 'react-hot-toast'

interface QuestionItem {
  id: number
  question: string
  category: string
}

const sampleQuestions: QuestionItem[] = [
  { id: 1, question: 'How do you optimize state management and rendering performance in a large-scale React application?', category: 'System Architecture' },
  { id: 2, question: 'Describe a situation where a database query became a performance bottleneck. How did you resolve it?', category: 'Database & Backend' },
  { id: 3, question: 'How do you handle microservices service discovery and token validation securely across FastAPI endpoints?', category: 'Security & Cloud' },
]

export function InterviewSimulatorPage() {
  const [mode, setMode] = useState<'text' | 'voice'>('text')
  const [currentQIndex, setCurrentQIndex] = useState(0)
  const [textAnswer, setTextAnswer] = useState('')
  const [isRecording, setIsRecording] = useState(false)
  const [transcript, setTranscript] = useState('')

  // AI Coach Chat
  const [messages, setMessages] = useState([
    { sender: 'ai', text: 'Hello! I am your AI Interview Coach. Ask me any question or request feedback on your answers!' },
  ])
  const [coachInput, setCoachInput] = useState('')

  const handleNextQuestion = () => {
    if (currentQIndex < sampleQuestions.length - 1) {
      setCurrentQIndex(currentQIndex + 1)
      setTextAnswer('')
      setTranscript('')
    } else {
      toast.success('Interview round completed! Feedback score: 92/100')
    }
  }

  const toggleRecording = () => {
    if (!isRecording) {
      setIsRecording(true)
      toast.success('Microphone activated. Listening...')
      setTimeout(() => {
        setTranscript('I optimize React rendering by utilizing React.memo, custom hooks, and virtualized lists for large datasets...')
      }, 2500)
    } else {
      setIsRecording(false)
      toast.success('Recording stopped. Processing speech transcript.')
    }
  }

  const handleSendCoach = () => {
    if (!coachInput.trim()) return
    const userMsg = { sender: 'user', text: coachInput }
    const aiMsg = { sender: 'ai', text: `Here is my feedback on "${coachInput}": Highlight metric-driven results such as "improved load speed by 40%".` }
    setMessages([...messages, userMsg, aiMsg])
    setCoachInput('')
  }

  const q = sampleQuestions[currentQIndex]

  return (
    <div className="space-y-8 pb-12">
      {/* Header & Mode Switcher */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white tracking-tight flex items-center gap-2">
            AI Interview & Coaching Simulator <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-ai-blue/20 text-ai-blue border border-ai-blue/30">Live Simulator</span>
          </h1>
          <p className="text-sm text-white/60 mt-1">Practice technical and behavioral interview questions with text or real-time voice feedback</p>
        </div>

        <div className="btn-flex-group">
          {(['text', 'voice'] as const).map((m) => (
            <button
              key={m}
              onClick={() => setMode(m)}
              className={cn(
                'px-4 py-2 rounded-xl text-xs font-bold uppercase tracking-wider border transition-all cursor-pointer capitalize flex items-center gap-2',
                mode === m
                  ? 'bg-ai-blue text-white border-ai-blue shadow-md shadow-ai-blue/30'
                  : 'bg-white/[0.04] text-white/60 border-white/10 hover:bg-white/[0.08]'
              )}
            >
              {m === 'text' ? '📝 Text Mode' : '🎙️ Voice Mode'}
            </button>
          ))}
        </div>
      </div>

      {/* Main Grid: Simulator + AI Coach Drawer */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2 Cols: Question & Response Console */}
        <div className="lg:col-span-2 space-y-6">
          <GlassCard padding="lg" glowColor="blue" className="space-y-4">
            <div className="flex items-center justify-between border-b border-white/[0.08] pb-3">
              <span className="text-xs font-bold text-ai-blue uppercase tracking-wider">
                Question {currentQIndex + 1} of {sampleQuestions.length} • {q.category}
              </span>
              <span className="text-[10px] bg-white/[0.06] text-white/70 px-2 py-0.5 rounded font-mono">
                Hard Complexity
              </span>
            </div>

            <h3 className="text-base font-bold text-white leading-relaxed">{q.question}</h3>

            {/* Mode Content */}
            {mode === 'text' ? (
              <div className="space-y-3">
                <textarea
                  value={textAnswer}
                  onChange={(e) => setTextAnswer(e.target.value)}
                  placeholder="Type your response here..."
                  rows={6}
                  className="w-full p-3 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white placeholder-white/40 focus:outline-none focus:border-ai-blue resize-none"
                />

                <div className="flex items-center justify-between">
                  <span className="text-[11px] text-white/40">{textAnswer.split(' ').filter(Boolean).length} words</span>
                  <GlassButton variant="primary" size="md" onClick={handleNextQuestion}>
                    Submit Answer & Next →
                  </GlassButton>
                </div>
              </div>
            ) : (
              <div className="space-y-6 text-center py-4">
                {/* Voice Visualizer Orbs */}
                <div className="flex items-center justify-center gap-2 h-16">
                  {[...Array(9)].map((_, i) => (
                    <motion.div
                      key={i}
                      animate={{
                        height: isRecording ? [12, 48, 16, 56, 12] : 12,
                      }}
                      transition={{
                        repeat: Infinity,
                        duration: 0.8 + i * 0.1,
                      }}
                      className={cn('w-2 rounded-full', isRecording ? 'bg-ai-blue shadow-lg shadow-ai-blue/50' : 'bg-white/20')}
                    />
                  ))}
                </div>

                <div className="space-y-2">
                  <GlassButton
                    variant={isRecording ? 'secondary' : 'primary'}
                    size="lg"
                    onClick={toggleRecording}
                    className="mx-auto"
                  >
                    {isRecording ? '🔴 Stop Recording' : '🎙️ Start Speaking'}
                  </GlassButton>
                  <p className="text-[11px] text-white/50">{isRecording ? 'Listening to your voice...' : 'Click mic button and speak your answer clearly'}</p>
                </div>

                {transcript && (
                  <div className="p-3 rounded-xl bg-white/[0.03] border border-white/10 text-left space-y-1">
                    <span className="text-[10px] font-bold uppercase text-white/40">Speech Transcript</span>
                    <p className="text-xs text-white/80 font-mono leading-relaxed">{transcript}</p>
                  </div>
                )}
              </div>
            )}
          </GlassCard>
        </div>

        {/* Right 1 Col: AI Coach Drawer */}
        <div className="space-y-6">
          <GlassCard padding="md" glowColor="purple" className="flex flex-col h-[460px]">
            <h3 className="text-xs font-bold text-white uppercase tracking-wider border-b border-white/[0.08] pb-2 shrink-0">
              🤖 AI Coach Feedback & Assistant
            </h3>

            {/* Messages Feed */}
            <div className="flex-1 overflow-y-auto space-y-3 py-3 text-xs pr-1">
              {messages.map((m, idx) => (
                <div
                  key={idx}
                  className={cn(
                    'p-3 rounded-xl max-w-[90%] leading-relaxed',
                    m.sender === 'user'
                      ? 'ml-auto bg-ai-blue text-white'
                      : 'mr-auto bg-white/[0.04] text-white/80 border border-white/10'
                  )}
                >
                  {m.text}
                </div>
              ))}
            </div>

            {/* Input Form */}
            <div className="shrink-0 pt-2 border-t border-white/[0.08] flex gap-2">
              <input
                type="text"
                value={coachInput}
                onChange={(e) => setCoachInput(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSendCoach()}
                placeholder="Ask coach for advice..."
                className="flex-1 px-3 py-1.5 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
              />
              <GlassButton variant="primary" size="sm" onClick={handleSendCoach}>
                Send
              </GlassButton>
            </div>
          </GlassCard>
        </div>
      </div>
    </div>
  )
}
