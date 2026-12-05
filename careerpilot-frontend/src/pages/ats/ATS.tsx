import { useState, useEffect, useCallback } from 'react'
import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/glass-card'
import { GlassButton } from '@/components/ui/glass-button'
import { cn } from '@/lib/utils'
import { atsApi, resumeApi } from '@/lib/api'
import toast from 'react-hot-toast'

interface SectionData {
  name: string
  score: number
  keywords: string[]
  missing: string[]
}

interface ATSReportData {
  id: string
  overall_score: number
  sections: SectionData[]
  strengths: string[]
  weaknesses: string[]
  recruiter_feedback: string
  ai_suggestions: string[]
  keyword_score: number
  formatting_score: number
  grammar_score: number
  readability_score: number
}

const mockReport: ATSReportData = {
  id: 'report-demo-101',
  overall_score: 88,
  keyword_score: 85,
  formatting_score: 92,
  grammar_score: 96,
  readability_score: 90,
  sections: [
    { name: 'Work Experience & Impact', score: 90, keywords: ['React', 'TypeScript', 'FastAPI', 'System Architecture'], missing: ['GraphQL', 'Docker'] },
    { name: 'Technical Skills Matrix', score: 85, keywords: ['State Management', 'TailwindCSS', 'REST APIs', 'SQL'], missing: ['Redis Cache', 'CI/CD Pipelines'] },
    { name: 'Education & Credentials', score: 95, keywords: ['B.S. Computer Science', 'Agile/Scrum'], missing: [] },
    { name: 'Projects & Highlights', score: 82, keywords: ['Open Source', 'Microservices'], missing: ['Unit Test Coverage'] },
  ],
  strengths: [
    'Strong quantifiable achievements (e.g. "improved latency by 35%")',
    'Clean, ATS-parsable font and section headings',
    'High match density for Senior Frontend & Fullstack roles',
  ],
  weaknesses: [
    'Missing cloud infrastructure keywords (AWS, Docker)',
    'Summary section could be more targeted to executive positions',
  ],
  recruiter_feedback: 'Candidate displays exceptional technical depth in frontend and backend integrations. Highly recommended for Senior Staff software positions.',
  ai_suggestions: [
    'Add "GraphQL" and "Redis Caching" to your technical skills list.',
    'Include metrics for team leadership and code review responsibilities.',
    'Format experience bullet points using the STAR method (Situation, Task, Action, Result).',
  ],
}

export function ATSPage() {
  const [loading, setLoading] = useState(false)
  const [report, setReport] = useState<ATSReportData | null>(mockReport)
  const [selectedResume, setSelectedResume] = useState('Senior_FullStack_Resume_v2.pdf')
  const [jdText, setJdText] = useState('')
  const [isAnalyzing, setIsAnalyzing] = useState(false)

  const handleRunAnalysis = () => {
    setIsAnalyzing(true)
    setTimeout(() => {
      setIsAnalyzing(false)
      toast.success('ATS Analysis complete! Score updated to 88%.')
    }, 1500)
  }

  const handleAutoFix = () => {
    toast.success('AI Auto-Fix applied! Missing keywords inserted seamlessly.')
    if (report) {
      setReport({
        ...report,
        overall_score: 94,
        keyword_score: 95,
        weaknesses: ['Minor wording tweaks remaining'],
      })
    }
  }

  return (
    <div className="space-y-8 pb-12">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white tracking-tight flex items-center gap-2">
            ATS Resume Analyzer <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-ai-blue/20 text-ai-blue border border-ai-blue/30">AI Powered</span>
          </h1>
          <p className="text-sm text-white/60 mt-1">Check how applicant tracking systems parse your resume against job specifications</p>
        </div>

        <div className="btn-flex-group">
          <GlassButton
            variant="secondary"
            size="md"
            icon={<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" x2="12" y1="15" y2="3"/></svg>}
            onClick={() => toast.success('Exporting ATS Diagnostic PDF...')}
          >
            Export Report PDF
          </GlassButton>
          <GlassButton
            variant="primary"
            size="md"
            icon={<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="m21.64 3.64-1.28-1.28a1.21 1.21 0 0 0-1.72 0L3.36 16.64a1.21 1.21 0 0 0 0 1.72l1.28 1.28a1.21 1.21 0 0 0 1.72 0L21.64 5.36a1.21 1.21 0 0 0 0-1.72Z"/><path d="m14 7 3 3"/></svg>}
            onClick={handleAutoFix}
          >
            AI One-Click Auto Fix
          </GlassButton>
        </div>
      </div>

      {/* Input Section Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <GlassCard padding="md" className="space-y-4">
          <h3 className="text-sm font-bold text-white uppercase tracking-wider">1. Select Target Resume</h3>
          <select
            value={selectedResume}
            onChange={(e) => setSelectedResume(e.target.value)}
            className="w-full px-3 py-2 text-xs bg-white/[0.05] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
          >
            <option value="Senior_FullStack_Resume_v2.pdf">Senior_FullStack_Resume_v2.pdf (Active)</option>
            <option value="Frontend_Engineer_Lead.pdf">Frontend_Engineer_Lead.pdf</option>
            <option value="General_Tech_Resume.pdf">General_Tech_Resume.pdf</option>
          </select>

          <div className="p-4 rounded-xl bg-white/[0.02] border border-white/[0.06] text-center space-y-2">
            <div className="w-10 h-10 rounded-xl bg-ai-blue/10 text-ai-blue flex items-center justify-center mx-auto border border-ai-blue/20">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/></svg>
            </div>
            <p className="text-xs font-semibold text-white">{selectedResume}</p>
            <p className="text-[11px] text-white/40">Parsed 2,410 words • PDF format</p>
          </div>
        </GlassCard>

        <GlassCard padding="md" className="lg:col-span-2 space-y-4">
          <h3 className="text-sm font-bold text-white uppercase tracking-wider">2. Target Job Description (Optional)</h3>
          <textarea
            value={jdText}
            onChange={(e) => setJdText(e.target.value)}
            placeholder="Paste target job posting description here to compare keyword match accuracy..."
            className="w-full h-28 p-3 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white placeholder-white/40 focus:outline-none focus:border-ai-blue resize-none"
          />
          <div className="flex justify-end">
            <GlassButton
              variant="primary"
              size="md"
              isLoading={isAnalyzing}
              onClick={handleRunAnalysis}
            >
              Analyze Resume ATS Match
            </GlassButton>
          </div>
        </GlassCard>
      </div>

      {/* Main Score Results */}
      {report && (
        <div className="space-y-6">
          {/* Top Score Meters */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
            <GlassCard padding="md" glowColor="blue" className="text-center sm:col-span-2 lg:col-span-1">
              <p className="text-xs font-bold uppercase tracking-wider text-white/50">Overall ATS Score</p>
              <div className="my-3 flex items-center justify-center">
                <div className="w-24 h-24 rounded-full bg-gradient-to-br from-ai-blue to-purple-600 flex items-center justify-center shadow-xl shadow-ai-blue/30 border-2 border-white/20">
                  <span className="text-3xl font-extrabold text-white">{report.overall_score}%</span>
                </div>
              </div>
              <span className="text-[11px] font-semibold text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">
                Excellent Match
              </span>
            </GlassCard>

            <GlassCard padding="sm" className="space-y-2">
              <p className="text-xs text-white/50 font-semibold">Keyword Match</p>
              <p className="text-2xl font-bold text-white">{report.keyword_score}%</p>
              <div className="h-1.5 w-full bg-white/10 rounded-full overflow-hidden">
                <div className="h-full bg-ai-blue rounded-full" style={{ width: `${report.keyword_score}%` }} />
              </div>
              <p className="text-[10px] text-white/40">18 / 22 keywords present</p>
            </GlassCard>

            <GlassCard padding="sm" className="space-y-2">
              <p className="text-xs text-white/50 font-semibold">Formatting Integrity</p>
              <p className="text-2xl font-bold text-white">{report.formatting_score}%</p>
              <div className="h-1.5 w-full bg-white/10 rounded-full overflow-hidden">
                <div className="h-full bg-emerald-400 rounded-full" style={{ width: `${report.formatting_score}%` }} />
              </div>
              <p className="text-[10px] text-white/40">No invalid tables or graphics</p>
            </GlassCard>

            <GlassCard padding="sm" className="space-y-2">
              <p className="text-xs text-white/50 font-semibold">Grammar & Syntax</p>
              <p className="text-2xl font-bold text-white">{report.grammar_score}%</p>
              <div className="h-1.5 w-full bg-white/10 rounded-full overflow-hidden">
                <div className="h-full bg-purple-400 rounded-full" style={{ width: `${report.grammar_score}%` }} />
              </div>
              <p className="text-[10px] text-white/40">0 syntax errors detected</p>
            </GlassCard>

            <GlassCard padding="sm" className="space-y-2">
              <p className="text-xs text-white/50 font-semibold">Readability Index</p>
              <p className="text-2xl font-bold text-white">{report.readability_score}%</p>
              <div className="h-1.5 w-full bg-white/10 rounded-full overflow-hidden">
                <div className="h-full bg-amber-400 rounded-full" style={{ width: `${report.readability_score}%` }} />
              </div>
              <p className="text-[10px] text-white/40">Optimal sentence length</p>
            </GlassCard>
          </div>

          {/* Section Score Breakdown */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Left: Section Breakdown */}
            <GlassCard padding="md" className="space-y-4">
              <h3 className="text-sm font-bold text-white uppercase tracking-wider border-b border-white/[0.08] pb-3">
                Section-by-Section Analysis
              </h3>
              <div className="space-y-4">
                {report.sections.map((sec) => (
                  <div key={sec.name} className="p-3.5 rounded-xl bg-white/[0.02] border border-white/[0.06] space-y-2">
                    <div className="flex items-center justify-between text-xs font-bold text-white">
                      <span>{sec.name}</span>
                      <span className="text-ai-blue">{sec.score}%</span>
                    </div>
                    <div className="h-1.5 w-full bg-white/10 rounded-full overflow-hidden">
                      <div className="h-full bg-ai-blue rounded-full" style={{ width: `${sec.score}%` }} />
                    </div>
                    <div className="flex flex-wrap items-center gap-1.5 pt-1">
                      <span className="text-[10px] font-semibold text-white/40">Matched:</span>
                      {sec.keywords.map((kw) => (
                        <span key={kw} className="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                          ✓ {kw}
                        </span>
                      ))}
                      {sec.missing.map((kw) => (
                        <span key={kw} className="text-[10px] px-2 py-0.5 rounded bg-rose-500/10 text-rose-400 border border-rose-500/20">
                          + {kw} (missing)
                        </span>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </GlassCard>

            {/* Right: AI Insights & Recruiter Feedback */}
            <div className="space-y-6">
              <GlassCard padding="md" className="space-y-3">
                <h3 className="text-sm font-bold text-white uppercase tracking-wider border-b border-white/[0.08] pb-3 flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-emerald-400" /> Key Strengths
                </h3>
                <ul className="space-y-2 text-xs text-white/80">
                  {report.strengths.map((str, i) => (
                    <li key={i} className="flex items-start gap-2">
                      <span className="text-emerald-400 shrink-0">✓</span>
                      <span>{str}</span>
                    </li>
                  ))}
                </ul>
              </GlassCard>

              <GlassCard padding="md" className="space-y-3" glowColor="blue">
                <h3 className="text-sm font-bold text-white uppercase tracking-wider border-b border-white/[0.08] pb-3 flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-ai-blue" /> AI Recommendations
                </h3>
                <ul className="space-y-2 text-xs text-white/80">
                  {report.ai_suggestions.map((sug, i) => (
                    <li key={i} className="flex items-start gap-2">
                      <span className="text-ai-blue shrink-0">→</span>
                      <span>{sug}</span>
                    </li>
                  ))}
                </ul>
              </GlassCard>

              <GlassCard padding="md" className="space-y-2 bg-gradient-to-br from-purple-900/20 to-transparent">
                <h4 className="text-xs font-bold text-purple-400 uppercase tracking-wider">Recruiter Persona Simulation</h4>
                <p className="text-xs text-white/90 italic leading-relaxed">
                  "{report.recruiter_feedback}"
                </p>
              </GlassCard>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
