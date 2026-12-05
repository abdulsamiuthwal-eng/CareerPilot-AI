import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { GlassCard } from '@/components/ui/glass-card'
import { GlassButton } from '@/components/ui/glass-button'
import { cn } from '@/lib/utils'
import toast from 'react-hot-toast'

interface FAQItem {
  question: string
  answer: string
  category: string
}

const faqs: FAQItem[] = [
  { question: 'How does the AI ATS Resume Analyzer score my resume?', answer: 'Our AI compares your resume against millions of job postings, evaluating formatting compliance, keyword density, section organization, and role relevance.', category: 'Resume & ATS' },
  { question: 'Can I conduct live voice mock interviews with AI?', answer: 'Yes! The Voice Interview module records your spoken responses, transcribes them in real-time, and calculates vocal confidence and technical accuracy.', category: 'Mock Interview' },
  { question: 'How do I download my generated cover letters?', answer: 'You can copy the generated text directly or click "Download Word Doc" / "Download PDF" in the Cover Letter workspace.', category: 'Cover Letters' },
  { question: 'Is my uploaded resume data secure and confidential?', answer: 'Yes. All data is encrypted at rest using AES-256 and transmitted over TLS 1.3. Your files are never shared with third parties.', category: 'Security & Privacy' },
]

export function HelpCenterPage() {
  const [searchQuery, setSearchQuery] = useState('')
  const [openIndex, setOpenIndex] = useState<number | null>(0)
  const [showSupportModal, setShowSupportModal] = useState(false)

  const filteredFaqs = faqs.filter(f =>
    f.question.toLowerCase().includes(searchQuery.toLowerCase()) ||
    f.answer.toLowerCase().includes(searchQuery.toLowerCase())
  )

  return (
    <div className="space-y-8 pb-12 max-w-4xl mx-auto">
      {/* Header */}
      <div className="text-center space-y-3">
        <h1 className="text-3xl font-bold text-white tracking-tight flex items-center justify-center gap-2">
          Help Center & Knowledgebase <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-ai-blue/20 text-ai-blue border border-ai-blue/30">24/7 Support</span>
        </h1>
        <p className="text-sm text-white/60 max-w-lg mx-auto">Find quick answers to common questions about CareerPilot AI or contact our engineering support team</p>

        {/* Search Bar */}
        <div className="max-w-md mx-auto pt-2">
          <input
            type="text"
            placeholder="Search FAQs and guides..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full px-4 py-3 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white placeholder-white/40 focus:outline-none focus:border-ai-blue shadow-lg"
          />
        </div>
      </div>

      {/* Frequently Asked Questions List */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-bold text-white uppercase tracking-wider">Frequently Asked Questions</h3>
          <GlassButton variant="secondary" size="sm" onClick={() => setShowSupportModal(true)}>
            Contact Support →
          </GlassButton>
        </div>

        {filteredFaqs.map((faq, i) => {
          const isOpen = openIndex === i

          return (
            <GlassCard
              key={i}
              padding="md"
              glowColor={isOpen ? 'blue' : 'none'}
              className="cursor-pointer border transition-all"
              onClick={() => setOpenIndex(isOpen ? null : i)}
            >
              <div className="flex items-center justify-between gap-4">
                <h4 className="text-xs font-bold text-white flex items-center gap-2">
                  <span className="text-ai-blue font-mono">Q:</span> {faq.question}
                </h4>
                <span className="text-white/40 text-xs">{isOpen ? '−' : '+'}</span>
              </div>

              <AnimatePresence>
                {isOpen && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    exit={{ opacity: 0, height: 0 }}
                    className="pt-3 mt-3 border-t border-white/[0.08] text-xs text-white/70 leading-relaxed font-sans"
                  >
                    {faq.answer}
                  </motion.div>
                )}
              </AnimatePresence>
            </GlassCard>
          )
        })}
      </div>

      {/* Support Modal */}
      {showSupportModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-md">
          <GlassCard padding="lg" glowColor="blue" className="max-w-md w-full space-y-4">
            <div className="flex items-center justify-between border-b border-white/[0.08] pb-3">
              <h3 className="text-sm font-bold text-white">Contact CareerPilot AI Support</h3>
              <button onClick={() => setShowSupportModal(false)} className="text-white/40 hover:text-white text-lg cursor-pointer">×</button>
            </div>
            <textarea
              placeholder="Describe your issue or feature request..."
              rows={4}
              className="w-full p-3 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white placeholder-white/40 focus:outline-none focus:border-ai-blue resize-none"
            />
            <div className="flex justify-end gap-2">
              <GlassButton variant="secondary" size="sm" onClick={() => setShowSupportModal(false)}>Cancel</GlassButton>
              <GlassButton variant="primary" size="sm" onClick={() => { toast.success('Support ticket submitted! Our team will respond within 2 hours.'); setShowSupportModal(false); }}>Submit Ticket</GlassButton>
            </div>
          </GlassCard>
        </div>
      )}
    </div>
  )
}
