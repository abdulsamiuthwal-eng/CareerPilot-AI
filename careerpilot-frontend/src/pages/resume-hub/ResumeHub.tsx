import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { GlassCard } from '@/components/ui/glass-card'
import { GlassButton } from '@/components/ui/glass-button'
import { cn } from '@/lib/utils'
import toast from 'react-hot-toast'

export function ResumeHubPage() {
  const [activeTab, setActiveTab] = useState<'ats' | 'builder' | 'cover_letter'>('ats')

  // --- ATS State ---
  const [atsScore, setAtsScore] = useState(88)
  const [isFixing, setIsFixing] = useState(false)

  // --- Builder State ---
  const [fullName, setFullName] = useState('Admin User')
  const [roleTitle, setRoleTitle] = useState('Senior Full Stack Architect')
  const [summary, setSummary] = useState('Experienced software engineer with 6+ years specializing in Python, React, and AI-driven web applications.')

  // --- Cover Letter State ---
  const [companyName, setCompanyName] = useState('Nexus AI Labs')
  const [targetRole, setTargetRole] = useState('Lead Full Stack Engineer')
  const [tone, setTone] = useState<'professional' | 'persuasive' | 'creative'>('professional')
  const [generatedLetter, setGeneratedLetter] = useState(
    `Dear Hiring Team at Nexus AI Labs,\n\nI am writing to express my enthusiastic interest in the Lead Full Stack Engineer position. With extensive experience building scalable FastAPI microservices and modern React glassmorphic interfaces, I am confident in driving high-impact technical initiatives at Nexus AI Labs.\n\nSincerely,\nAdmin User`
  )

  const handleAutoFixATS = () => {
    setIsFixing(true)
    setTimeout(() => {
      setAtsScore(96)
      setIsFixing(false)
      toast.success('ATS keywords and section formatting optimized to 96%!')
    }, 1200)
  }

  const handleGenerateCoverLetter = () => {
    toast.success(`Generated ${tone} cover letter for ${companyName}!`)
  }

  return (
    <div className="space-y-8 pb-12">
      {/* Header & Main Workspace Title */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white tracking-tight flex items-center gap-2">
            Resume & ATS Workspace <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-ai-blue/20 text-ai-blue border border-ai-blue/30">AI Powered</span>
          </h1>
          <p className="text-sm text-white/60 mt-1">Unified suite for ATS optimization, interactive resume building, and cover letters</p>
        </div>

        <div className="btn-flex-group">
          <GlassButton
            variant="secondary"
            size="md"
            icon={<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" x2="12" y1="15" y2="3"/></svg>}
            onClick={() => toast.success('Exporting PDF document...')}
          >
            Export PDF
          </GlassButton>
        </div>
      </div>

      {/* Main Tab Switcher Bar */}
      <GlassCard padding="sm" className="flex items-center gap-2">
        {[
          { id: 'ats', label: 'ATS Analyzer & Score', badge: `${atsScore}%` },
          { id: 'builder', label: 'Resume Builder' },
          { id: 'cover_letter', label: 'Cover Letter Generator' },
        ].map((t) => (
          <button
            key={t.id}
            onClick={() => setActiveTab(t.id as any)}
            className={cn(
              'px-4 py-2 rounded-xl text-xs font-bold uppercase tracking-wider border transition-all cursor-pointer flex items-center gap-2',
              activeTab === t.id
                ? 'bg-ai-blue text-white border-ai-blue shadow-md shadow-ai-blue/30'
                : 'bg-white/[0.04] text-white/60 border-white/10 hover:bg-white/[0.08]'
            )}
          >
            {t.label}
            {t.badge && (
              <span className="text-[10px] bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 px-1.5 py-0.5 rounded-md">
                {t.badge}
              </span>
            )}
          </button>
        ))}
      </GlassCard>

      {/* Tab Contents */}
      <AnimatePresence mode="wait">
        {/* TAB 1: ATS ANALYZER */}
        {activeTab === 'ats' && (
          <motion.div
            key="ats"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="grid grid-cols-1 lg:grid-cols-3 gap-6"
          >
            <GlassCard padding="lg" glowColor="emerald" className="lg:col-span-1 text-center space-y-4 flex flex-col justify-center items-center">
              <div className="relative w-36 h-36 flex items-center justify-center">
                <svg className="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                  <circle cx="50" cy="50" r="42" stroke="currentColor" strokeWidth="8" className="text-white/10" fill="transparent" />
                  <circle
                    cx="50"
                    cy="50"
                    r="42"
                    stroke="currentColor"
                    strokeWidth="8"
                    strokeDasharray={264}
                    strokeDashoffset={264 - (264 * atsScore) / 100}
                    strokeLinecap="round"
                    className="text-emerald-400 transition-all duration-1000"
                    fill="transparent"
                  />
                </svg>
                <div className="absolute text-center">
                  <span className="text-3xl font-extrabold text-white">{atsScore}%</span>
                  <span className="block text-[10px] text-white/50 uppercase font-semibold">ATS Compatibility</span>
                </div>
              </div>

              <div className="space-y-1">
                <h3 className="text-sm font-bold text-white">Top 5% Candidate Score</h3>
                <p className="text-xs text-white/60">Your resume easily bypasses automated recruiter filters.</p>
              </div>

              <GlassButton variant="primary" size="md" isLoading={isFixing} onClick={handleAutoFixATS} className="w-full">
                ⚡ Auto-Fix Resume Keywords
              </GlassButton>
            </GlassCard>

            <GlassCard padding="lg" glowColor="blue" className="lg:col-span-2 space-y-4">
              <h3 className="text-sm font-bold text-white uppercase tracking-wider border-b border-white/[0.08] pb-3">
                Section Breakdown & Keywords
              </h3>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {[
                  { name: 'Formatting & Layout', score: 100, desc: 'Clean single column, standard margins' },
                  { name: 'Keyword Alignment', score: 85, desc: 'Matched 14/16 core technical terms' },
                  { name: 'Action Verbs', score: 92, desc: 'Strong impact bullet points' },
                  { name: 'Measurable Metrics', score: 78, desc: 'Include more quantifiable results' },
                ].map((s) => (
                  <div key={s.name} className="p-3 rounded-xl bg-white/[0.02] border border-white/[0.06] space-y-2">
                    <div className="flex items-center justify-between text-xs font-bold text-white">
                      <span>{s.name}</span>
                      <span className="text-emerald-400 font-mono">{s.score}%</span>
                    </div>
                    <div className="h-1.5 w-full bg-white/10 rounded-full overflow-hidden">
                      <div className="h-full bg-gradient-to-r from-ai-blue to-emerald-400 rounded-full" style={{ width: `${s.score}%` }} />
                    </div>
                    <p className="text-[11px] text-white/50">{s.desc}</p>
                  </div>
                ))}
              </div>
            </GlassCard>
          </motion.div>
        )}

        {/* TAB 2: RESUME BUILDER */}
        {activeTab === 'builder' && (
          <motion.div
            key="builder"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="grid grid-cols-1 lg:grid-cols-2 gap-6"
          >
            <GlassCard padding="lg" glowColor="blue" className="space-y-4">
              <h3 className="text-sm font-bold text-white uppercase tracking-wider border-b border-white/[0.08] pb-3">
                Edit Resume Information
              </h3>

              <div className="space-y-3">
                <div>
                  <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Full Name</label>
                  <input
                    type="text"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
                  />
                </div>

                <div>
                  <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Target Role Title</label>
                  <input
                    type="text"
                    value={roleTitle}
                    onChange={(e) => setRoleTitle(e.target.value)}
                    className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
                  />
                </div>

                <div>
                  <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Professional Summary</label>
                  <textarea
                    value={summary}
                    onChange={(e) => setSummary(e.target.value)}
                    rows={4}
                    className="w-full p-3 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue resize-none"
                  />
                </div>
              </div>
            </GlassCard>

            {/* Live Resume Preview Card */}
            <GlassCard padding="lg" glowColor="purple" className="space-y-4 bg-white/[0.03]">
              <div className="flex items-center justify-between border-b border-white/[0.08] pb-3">
                <span className="text-xs font-bold text-white/50 uppercase">Live Preview</span>
                <span className="text-[10px] font-semibold text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">ATS Compliant</span>
              </div>

              <div className="p-6 rounded-xl bg-white text-slate-900 shadow-2xl space-y-4 text-xs font-sans">
                <div className="border-b border-slate-200 pb-3">
                  <h2 className="text-lg font-bold text-slate-900">{fullName}</h2>
                  <p className="text-xs text-ai-blue font-medium">{roleTitle}</p>
                </div>

                <div>
                  <h4 className="text-[11px] font-bold uppercase tracking-wider text-slate-500 mb-1">Summary</h4>
                  <p className="text-xs text-slate-700 leading-relaxed">{summary}</p>
                </div>
              </div>
            </GlassCard>
          </motion.div>
        )}

        {/* TAB 3: COVER LETTER GENERATOR */}
        {activeTab === 'cover_letter' && (
          <motion.div
            key="cover_letter"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="grid grid-cols-1 lg:grid-cols-3 gap-6"
          >
            <GlassCard padding="lg" glowColor="blue" className="lg:col-span-1 space-y-4">
              <h3 className="text-sm font-bold text-white uppercase tracking-wider border-b border-white/[0.08] pb-3">
                Target Job Info
              </h3>

              <div className="space-y-3">
                <div>
                  <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Company Name</label>
                  <input
                    type="text"
                    value={companyName}
                    onChange={(e) => setCompanyName(e.target.value)}
                    className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
                  />
                </div>

                <div>
                  <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Target Position</label>
                  <input
                    type="text"
                    value={targetRole}
                    onChange={(e) => setTargetRole(e.target.value)}
                    className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
                  />
                </div>

                <div>
                  <label className="block text-[11px] font-bold text-white/50 uppercase mb-2">Tone</label>
                  <div className="flex gap-2">
                    {(['professional', 'persuasive', 'creative'] as const).map((t) => (
                      <button
                        key={t}
                        onClick={() => setTone(t)}
                        className={cn(
                          'px-2.5 py-1 rounded-lg text-[10px] font-bold uppercase transition-all cursor-pointer capitalize border',
                          tone === t
                            ? 'bg-ai-blue text-white border-ai-blue'
                            : 'bg-white/[0.04] text-white/50 border-white/10'
                        )}
                      >
                        {t}
                      </button>
                    ))}
                  </div>
                </div>

                <GlassButton variant="primary" size="md" onClick={handleGenerateCoverLetter} className="w-full mt-2">
                  ✨ Generate Cover Letter
                </GlassButton>
              </div>
            </GlassCard>

            <GlassCard padding="lg" glowColor="purple" className="lg:col-span-2 space-y-4">
              <div className="flex items-center justify-between border-b border-white/[0.08] pb-3">
                <h3 className="text-sm font-bold text-white uppercase tracking-wider">AI Generated Cover Letter</h3>
                <GlassButton
                  variant="secondary"
                  size="sm"
                  onClick={() => {
                    navigator.clipboard.writeText(generatedLetter)
                    toast.success('Cover letter copied to clipboard!')
                  }}
                >
                  Copy Text
                </GlassButton>
              </div>

              <textarea
                value={generatedLetter}
                onChange={(e) => setGeneratedLetter(e.target.value)}
                rows={10}
                className="w-full p-4 text-xs font-mono bg-white/[0.03] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue leading-relaxed resize-none"
              />
            </GlassCard>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
