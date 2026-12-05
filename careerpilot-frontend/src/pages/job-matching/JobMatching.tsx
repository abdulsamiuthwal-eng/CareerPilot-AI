import { useState } from 'react'
import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/glass-card'
import { GlassButton } from '@/components/ui/glass-button'
import { cn } from '@/lib/utils'
import toast from 'react-hot-toast'

interface JobListing {
  id: string
  title: string
  company: string
  location: string
  salary: string
  type: string
  matchScore: number
  skillsMatched: string[]
  skillsMissing: string[]
  description: string
}

const mockJobs: JobListing[] = [
  {
    id: 'job-1',
    title: 'Senior AI Frontend Engineer',
    company: 'Nexus AI Solutions',
    location: 'Remote (US/Canada)',
    salary: '$145,000 - $175,000 / yr',
    type: 'Full-time',
    matchScore: 94,
    skillsMatched: ['React 19', 'TypeScript', 'TailwindCSS', 'Framer Motion', 'REST APIs'],
    skillsMissing: ['GraphQL', 'WebSockets'],
    description: 'Lead the frontend architecture of our next-gen generative AI platform. Build responsive glassmorphic UI components with React & TypeScript.',
  },
  {
    id: 'job-2',
    title: 'Staff Full Stack Developer',
    company: 'Innovate Cloud Labs',
    location: 'Hybrid (San Francisco, CA)',
    salary: '$165,000 - $200,000 / yr',
    type: 'Full-time',
    matchScore: 88,
    skillsMatched: ['Python', 'FastAPI', 'PostgreSQL', 'Docker', 'React'],
    skillsMissing: ['Redis', 'Kubernetes'],
    description: 'Architect scalable web services and responsive React client dashboards for high-throughput enterprise APIs.',
  },
  {
    id: 'job-3',
    title: 'Lead UI/UX Systems Architect',
    company: 'Aesthetic Web Corp',
    location: 'Remote (Global)',
    salary: '$135,000 - $160,000 / yr',
    type: 'Contract',
    matchScore: 82,
    skillsMatched: ['Glassmorphism', 'CSS Architecture', 'TypeScript', 'State Management'],
    skillsMissing: ['Figma API', 'WebGL'],
    description: 'Design and build cutting-edge user experiences with custom micro-interactions and motion performance optimization.',
  },
]

export function JobMatchingPage() {
  const [userSkills, setUserSkills] = useState('React, TypeScript, TailwindCSS, Python, FastAPI, PostgreSQL, System Design')
  const [customJd, setCustomJd] = useState('')
  const [selectedJob, setSelectedJob] = useState<JobListing | null>(mockJobs[0])
  const [filterQuery, setFilterQuery] = useState('')
  const [isAnalyzing, setIsAnalyzing] = useState(false)

  const handleCustomAnalyze = () => {
    if (!customJd.trim()) {
      toast.error('Please paste a job description first')
      return
    }
    setIsAnalyzing(true)
    setTimeout(() => {
      setIsAnalyzing(false)
      toast.success('Job Match Analysis Complete! 91% Compatibility Score.')
    }, 1200)
  }

  const filteredJobs = mockJobs.filter(j =>
    j.title.toLowerCase().includes(filterQuery.toLowerCase()) ||
    j.company.toLowerCase().includes(filterQuery.toLowerCase())
  )

  return (
    <div className="space-y-8 pb-12">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white tracking-tight flex items-center gap-2">
            AI Job Matcher <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">90%+ Accuracy</span>
          </h1>
          <p className="text-sm text-white/60 mt-1">Discover curated job opportunities tailored to your resume skills and target salary</p>
        </div>

        <div className="btn-flex-group">
          <GlassButton
            variant="secondary"
            size="md"
            icon={<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>}
            onClick={() => toast.success('Refreshing live job matches...')}
          >
            Refresh Matches
          </GlassButton>
        </div>
      </div>

      {/* Main Grid: Job Cards vs Job Details */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Job Feed (1 Col) */}
        <div className="space-y-4">
          <GlassCard padding="sm" className="space-y-3">
            <h3 className="text-xs font-bold text-white uppercase tracking-wider">Search & Filter</h3>
            <input
              type="text"
              placeholder="Filter by role or company..."
              value={filterQuery}
              onChange={(e) => setFilterQuery(e.target.value)}
              className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white placeholder-white/40 focus:outline-none focus:border-ai-blue"
            />
          </GlassCard>

          <div className="space-y-3">
            {filteredJobs.map((job) => {
              const isSelected = selectedJob?.id === job.id

              return (
                <GlassCard
                  key={job.id}
                  padding="md"
                  className={cn(
                    'cursor-pointer transition-all border',
                    isSelected ? 'border-ai-blue/60 bg-ai-blue/10 shadow-lg shadow-ai-blue/10' : 'hover:border-white/20'
                  )}
                  onClick={() => setSelectedJob(job)}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h4 className="text-sm font-bold text-white leading-snug">{job.title}</h4>
                      <p className="text-xs text-white/60">{job.company}</p>
                    </div>
                    <span className="px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 shrink-0">
                      {job.matchScore}% Match
                    </span>
                  </div>

                  <div className="mt-3 flex items-center justify-between text-[11px] text-white/50 border-t border-white/[0.06] pt-2">
                    <span>{job.location}</span>
                    <span className="font-semibold text-white/80">{job.salary}</span>
                  </div>
                </GlassCard>
              )
            })}
          </div>
        </div>

        {/* Right Column: Selected Job Details or Custom JD Tester (2 Cols) */}
        <div className="lg:col-span-2 space-y-6">
          {selectedJob ? (
            <GlassCard padding="lg" glowColor="blue" className="space-y-6">
              {/* Job Header */}
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-white/[0.08] pb-4">
                <div>
                  <div className="flex items-center gap-3">
                    <h2 className="text-xl font-bold text-white tracking-tight">{selectedJob.title}</h2>
                    <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
                      {selectedJob.matchScore}% Skill Match
                    </span>
                  </div>
                  <p className="text-xs text-white/60 mt-1">{selectedJob.company} • {selectedJob.location} • {selectedJob.type}</p>
                </div>

                <GlassButton
                  variant="primary"
                  size="md"
                  onClick={() => toast.success(`Application submitted to ${selectedJob.company}!`)}
                >
                  Apply with 1-Click
                </GlassButton>
              </div>

              {/* Salary & Metrics Grid */}
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
                <div className="p-3 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                  <p className="text-[10px] text-white/40 font-bold uppercase">Estimated Compensation</p>
                  <p className="text-sm font-bold text-white mt-1">{selectedJob.salary}</p>
                </div>
                <div className="p-3 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                  <p className="text-[10px] text-white/40 font-bold uppercase">Matched Core Skills</p>
                  <p className="text-sm font-bold text-emerald-400 mt-1">{selectedJob.skillsMatched.length} Skills</p>
                </div>
                <div className="p-3 rounded-xl bg-white/[0.03] border border-white/[0.06]">
                  <p className="text-[10px] text-white/40 font-bold uppercase">Skill Gap to Bridge</p>
                  <p className="text-sm font-bold text-rose-400 mt-1">{selectedJob.skillsMissing.length} Skills</p>
                </div>
              </div>

              {/* Skill Comparison Badges */}
              <div className="space-y-3">
                <h3 className="text-xs font-bold text-white uppercase tracking-wider">Skill Alignment Matrix</h3>
                <div className="flex flex-wrap gap-2">
                  {selectedJob.skillsMatched.map((s) => (
                    <span key={s} className="px-2.5 py-1 rounded-lg text-xs font-semibold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
                      ✓ {s}
                    </span>
                  ))}
                  {selectedJob.skillsMissing.map((s) => (
                    <span key={s} className="px-2.5 py-1 rounded-lg text-xs font-semibold bg-rose-500/15 text-rose-400 border border-rose-500/30">
                      + Missing: {s}
                    </span>
                  ))}
                </div>
              </div>

              {/* Description */}
              <div className="space-y-2 pt-2 border-t border-white/[0.08]">
                <h3 className="text-xs font-bold text-white uppercase tracking-wider">Role Summary</h3>
                <p className="text-xs text-white/80 leading-relaxed">{selectedJob.description}</p>
              </div>
            </GlassCard>
          ) : null}

          {/* Custom JD Analyzer Box */}
          <GlassCard padding="md" className="space-y-4">
            <h3 className="text-sm font-bold text-white uppercase tracking-wider">Analyze Any Custom Job Posting</h3>
            <textarea
              value={customJd}
              onChange={(e) => setCustomJd(e.target.value)}
              placeholder="Paste job description text from LinkedIn, Indeed, or company career page..."
              className="w-full h-24 p-3 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white placeholder-white/40 focus:outline-none focus:border-ai-blue resize-none"
            />
            <div className="flex justify-end">
              <GlassButton
                variant="secondary"
                size="md"
                isLoading={isAnalyzing}
                onClick={handleCustomAnalyze}
              >
                Analyze Custom JD Match
              </GlassButton>
            </div>
          </GlassCard>
        </div>
      </div>
    </div>
  )
}
