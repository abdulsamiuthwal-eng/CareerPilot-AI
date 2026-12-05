import { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { GlassCard } from '@/components/ui/glass-card'
import { GlassButton } from '@/components/ui/glass-button'
import { cn } from '@/lib/utils'
import toast from 'react-hot-toast'

interface ChatMessage {
  id: string
  sender: 'user' | 'ai'
  text: string
  timestamp: string
}

const suggestedPrompts = [
  'How do I negotiate a $160k salary offer for a Senior React role?',
  'What system design topics should I study for tech lead interviews?',
  'Analyze key differences between GraphQL and REST for microservices.',
  'How to reword resume bullet points using the STAR format?',
]

export function CareerCoachPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: 'm-1',
      sender: 'ai',
      text: 'Hello Admin! I am your AI Career Coach. I can analyze your resume ATS score, practice mock technical questions, or give executive salary negotiation advice. What would you like to explore today?',
      timestamp: 'Just now',
    },
  ])
  const [inputText, setInputText] = useState('')
  const [isTyping, setIsTyping] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages, isTyping])

  const handleSendMessage = (textToSend?: string) => {
    const query = textToSend || inputText
    if (!query.trim()) return

    const userMsg: ChatMessage = {
      id: `usr-${Date.now()}`,
      sender: 'user',
      text: query,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    }

    setMessages((prev) => [...prev, userMsg])
    if (!textToSend) setInputText('')
    setIsTyping(true)

    setTimeout(() => {
      setIsTyping(false)
      const aiResponse: ChatMessage = {
        id: `ai-${Date.now()}`,
        sender: 'ai',
        text: `Based on your profile as a Senior Full Stack Engineer, here is my recommendation:\n\n1. Focus on **quantifying technical impact** (e.g., latency reduction, API throughput, cloud cost savings).\n2. Highlight expertise in **React 19, TypeScript, and FastAPI** for competitive positioning.\n3. Practice explaining architectural tradeoffs clearly during system design rounds.`,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      }
      setMessages((prev) => [...prev, aiResponse])
    }, 1300)
  }

  return (
    <div className="space-y-6 pb-12">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white tracking-tight flex items-center gap-2">
            AI Career Advisor <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-ai-blue/20 text-ai-blue border border-ai-blue/30">24/7 Mentorship</span>
          </h1>
          <p className="text-sm text-white/60 mt-1">Get real-time answers on resume tuning, interview tactics, and career progression</p>
        </div>

        <GlassButton
          variant="secondary"
          size="md"
          icon={<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M3 6h18M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>}
          onClick={() => {
            setMessages([messages[0]])
            toast.success('Chat history cleared')
          }}
        >
          Clear Chat
        </GlassButton>
      </div>

      {/* Suggested Prompt Pills */}
      <div className="flex flex-wrap gap-2">
        {suggestedPrompts.map((p, i) => (
          <button
            key={i}
            onClick={() => handleSendMessage(p)}
            className="px-3 py-1.5 rounded-xl text-xs font-medium bg-white/[0.04] text-white/70 border border-white/10 hover:border-ai-blue/40 hover:text-white transition-all cursor-pointer text-left"
          >
            💡 {p}
          </button>
        ))}
      </div>

      {/* Chat Messages Container */}
      <GlassCard padding="none" glowColor="blue" className="h-[520px] flex flex-col justify-between overflow-hidden">
        {/* Messages Scroll Area */}
        <div className="flex-1 p-6 overflow-y-auto scrollbar-custom space-y-4">
          {messages.map((msg) => (
            <motion.div
              key={msg.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className={cn(
                'flex gap-3 max-w-3xl',
                msg.sender === 'user' ? 'ml-auto flex-row-reverse' : ''
              )}
            >
              <div
                className={cn(
                  'w-8 h-8 rounded-xl flex items-center justify-center shrink-0 text-xs font-bold shadow-md',
                  msg.sender === 'user'
                    ? 'bg-gradient-to-br from-ai-blue to-sky-blue text-white'
                    : 'bg-gradient-to-br from-purple-600 to-ai-blue text-white'
                )}
              >
                {msg.sender === 'user' ? 'AU' : 'AI'}
              </div>

              <div
                className={cn(
                  'p-4 rounded-2xl text-xs leading-relaxed space-y-2 border backdrop-blur-md shadow-lg',
                  msg.sender === 'user'
                    ? 'bg-ai-blue/20 text-white border-ai-blue/30 rounded-tr-none'
                    : 'bg-white/[0.04] text-white/90 border-white/10 rounded-tl-none'
                )}
              >
                <div className="whitespace-pre-wrap">{msg.text}</div>
                <div className="text-[10px] text-white/40 text-right">{msg.timestamp}</div>
              </div>
            </motion.div>
          ))}

          {isTyping && (
            <div className="flex items-center gap-2 text-xs text-ai-blue font-semibold pl-11">
              <span className="w-2 h-2 rounded-full bg-ai-blue animate-ping" />
              AI Coach is thinking...
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Bottom Input Field Bar */}
        <div className="p-4 border-t border-white/[0.08] bg-white/[0.02] flex items-center gap-3">
          <input
            type="text"
            placeholder="Ask your career coach anything..."
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSendMessage()}
            className="flex-1 px-4 py-2.5 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white placeholder-white/40 focus:outline-none focus:border-ai-blue"
          />
          <GlassButton
            variant="primary"
            size="md"
            icon={<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>}
            onClick={() => handleSendMessage()}
          >
            Send
          </GlassButton>
        </div>
      </GlassCard>
    </div>
  )
}
