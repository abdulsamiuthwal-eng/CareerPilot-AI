import { useState } from 'react'
import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/glass-card'
import { GlassButton } from '@/components/ui/glass-button'
import { cn } from '@/lib/utils'
import toast from 'react-hot-toast'

const sampleCoverLetter = `Dear Hiring Manager,

I am writing to express my strong enthusiasm for the Senior AI Frontend Engineer position at Nexus AI. With over 6 years of experience building scalable web architectures, modern reactive UIs, and integrating state-of-the-art AI endpoints, I am confident in my ability to make an immediate impact on your product roadmap.

In my recent role as Staff Frontend Developer, I spearheaded the deployment of an enterprise design system using React 19, TypeScript, and TailwindCSS—reducing load latency by 42% and raising user engagement across 100k+ monthly active users. Furthermore, my expertise in configuring FastAPI backends and GraphQL services aligns directly with Nexus AI’s commitment to high-performance cloud solutions.

What excites me most about Nexus AI is your dedication to democratizing AI career tools. I am eager to bring my technical rigor, proactive problem-solving, and passion for UI elegance to your team.

Thank you for your time and consideration. I look forward to the opportunity to discuss how my background and technical skills align with your goals.

Sincerely,
Admin User
Senior Full Stack Engineer
admin@careerpilot.ai | +1 (555) 019-2831`

export function CoverLetterPage() {
  const [company, setCompany] = useState('Nexus AI Solutions')
  const [role, setRole] = useState('Senior AI Frontend Engineer')
  const [hiringManager, setHiringManager] = useState('Hiring Manager')
  const [tone, setTone] = useState<'professional' | 'persuasive' | 'creative'>('professional')
  const [jdText, setJdText] = useState('')
  const [letterContent, setLetterContent] = useState(sampleCoverLetter)
  const [isGenerating, setIsGenerating] = useState(false)

  const handleGenerate = () => {
    if (!company || !role) {
      toast.error('Please specify company name and target role')
      return
    }
    setIsGenerating(true)
    setTimeout(() => {
      setIsGenerating(false)
      toast.success(`AI Cover Letter generated with ${tone} tone!`)
    }, 1300)
  }

  const handleCopy = () => {
    navigator.clipboard.writeText(letterContent)
    toast.success('Cover letter copied to clipboard!')
  }

  const handleDownload = () => {
    toast.success('Downloading Cover Letter (.DOCX format)...')
  }

  return (
    <div className="space-y-8 pb-12">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white tracking-tight flex items-center gap-2">
            AI Cover Letter Generator <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-ai-blue/20 text-ai-blue border border-ai-blue/30">Targeted AI</span>
          </h1>
          <p className="text-sm text-white/60 mt-1">Generate highly personalized, persuasive cover letters matched to any job description</p>
        </div>

        <div className="btn-flex-group">
          <GlassButton
            variant="secondary"
            size="md"
            icon={<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/></svg>}
            onClick={handleCopy}
          >
            Copy Text
          </GlassButton>
          <GlassButton
            variant="primary"
            size="md"
            icon={<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" x2="12" y1="15" y2="3"/></svg>}
            onClick={handleDownload}
          >
            Download Word Doc
          </GlassButton>
        </div>
      </div>

      {/* Grid: Config Form vs Generated Preview */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Input Form (5 Cols) */}
        <div className="lg:col-span-5 space-y-4">
          <GlassCard padding="md" className="space-y-4">
            <h3 className="text-sm font-bold text-white uppercase tracking-wider border-b border-white/[0.08] pb-3">
              Application Details
            </h3>

            <div className="space-y-3">
              <div>
                <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Company Name</label>
                <input
                  type="text"
                  value={company}
                  onChange={(e) => setCompany(e.target.value)}
                  placeholder="e.g. Nexus AI, Google, Meta"
                  className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
                />
              </div>

              <div>
                <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Target Role Title</label>
                <input
                  type="text"
                  value={role}
                  onChange={(e) => setRole(e.target.value)}
                  placeholder="e.g. Senior Frontend Engineer"
                  className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
                />
              </div>

              <div>
                <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Hiring Manager Name (Optional)</label>
                <input
                  type="text"
                  value={hiringManager}
                  onChange={(e) => setHiringManager(e.target.value)}
                  placeholder="e.g. Sarah Jenkins or Hiring Team"
                  className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
                />
              </div>

              <div>
                <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Tone & Voice</label>
                <div className="grid grid-cols-3 gap-2">
                  {(['professional', 'persuasive', 'creative'] as const).map((t) => (
                    <button
                      key={t}
                      onClick={() => setTone(t)}
                      className={cn(
                        'py-1.5 px-2 rounded-xl text-xs font-semibold capitalize border transition-all cursor-pointer text-center',
                        tone === t
                          ? 'bg-ai-blue/20 text-ai-blue border-ai-blue/50'
                          : 'bg-white/[0.04] text-white/60 border-white/10 hover:bg-white/[0.08]'
                      )}
                    >
                      {t}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Job Spec Context (Optional)</label>
                <textarea
                  value={jdText}
                  onChange={(e) => setJdText(e.target.value)}
                  placeholder="Paste specific job requirement details..."
                  rows={3}
                  className="w-full p-2.5 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white placeholder-white/40 focus:outline-none focus:border-ai-blue resize-none"
                />
              </div>

              <div className="pt-2">
                <GlassButton
                  variant="primary"
                  size="md"
                  className="w-full"
                  isLoading={isGenerating}
                  onClick={handleGenerate}
                >
                  Generate AI Cover Letter
                </GlassButton>
              </div>
            </div>
          </GlassCard>
        </div>

        {/* Generated Letter Preview (7 Cols) */}
        <div className="lg:col-span-7">
          <GlassCard padding="lg" glowColor="blue" className="bg-[#18181F]/90 border border-white/15 min-h-[580px] shadow-2xl flex flex-col justify-between">
            <div className="space-y-4">
              <div className="flex items-center justify-between border-b border-white/10 pb-3">
                <span className="text-xs font-bold text-ai-blue uppercase tracking-widest">Target: {company} — {role}</span>
                <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 font-semibold border border-emerald-500/20">
                  Ready to Send
                </span>
              </div>

              <textarea
                value={letterContent}
                onChange={(e) => setLetterContent(e.target.value)}
                rows={18}
                className="w-full p-4 text-xs bg-transparent text-white/90 leading-relaxed font-sans focus:outline-none resize-none border border-transparent focus:border-white/10 rounded-xl transition-all"
              />
            </div>

            <div className="flex items-center justify-between border-t border-white/10 pt-4 text-xs text-white/40">
              <span>Length: 264 words</span>
              <span>Click text above to edit manually anytime</span>
            </div>
          </GlassCard>
        </div>
      </div>
    </div>
  )
}
