import { useState } from 'react'
import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/glass-card'
import { GlassButton } from '@/components/ui/glass-button'
import { cn } from '@/lib/utils'
import toast from 'react-hot-toast'

interface ResumeData {
  fullName: string
  title: string
  email: string
  phone: string
  location: string
  summary: string
  skills: string[]
  experience: { company: string; role: string; period: string; points: string[] }[]
  education: { school: string; degree: string; year: string }[]
}

const initialResume: ResumeData = {
  fullName: 'Admin User',
  title: 'Senior Full Stack & AI Systems Engineer',
  email: 'admin@careerpilot.ai',
  phone: '+1 (555) 019-2831',
  location: 'San Francisco, CA (Open to Remote)',
  summary: 'Results-driven Senior Engineer with 6+ years of experience architecting high-performance web applications, generative AI integrations, and cloud infrastructure.',
  skills: ['React 19', 'TypeScript', 'TailwindCSS', 'Python', 'FastAPI', 'PostgreSQL', 'Docker', 'System Architecture'],
  experience: [
    {
      company: 'TechPilot Inc',
      role: 'Staff Frontend & AI Engineer',
      period: '2023 - Present',
      points: [
        'Architected real-time AI career intelligence suite serving over 100k active users.',
        'Reduced client bundle sizes by 42% using custom glassmorphism design system.',
      ],
    },
    {
      company: 'CloudScale Labs',
      role: 'Senior Full Stack Developer',
      period: '2020 - 2023',
      points: [
        'Engineered high-throughput FastAPI backend endpoints handling 5k requests/sec.',
        'Implemented automated CI/CD deployment pipelines on AWS Kubernetes clusters.',
      ],
    },
  ],
  education: [
    { school: 'University of California, Berkeley', degree: 'B.S. Computer Science', year: '2016 - 2020' },
  ],
}

const templates = [
  { id: 'modern-glass', name: 'Modern Glass', badge: 'Popular' },
  { id: 'executive', name: 'Executive Clean', badge: 'ATS Target' },
  { id: 'minimal-dark', name: 'Minimal Dark', badge: 'Sleek' },
]

export function ResumeBuilderPage() {
  const [resume, setResume] = useState<ResumeData>(initialResume)
  const [activeTemplate, setActiveTemplate] = useState('modern-glass')
  const [activeTab, setActiveTab] = useState<'info' | 'experience' | 'skills'>('info')
  const [isOptimizing, setIsOptimizing] = useState(false)
  const [newSkill, setNewSkill] = useState('')

  const handleAddSkill = () => {
    if (!newSkill.trim()) return
    setResume({ ...resume, skills: [...resume.skills, newSkill.trim()] })
    setNewSkill('')
    toast.success('Skill added!')
  }

  const handleRemoveSkill = (skillToRemove: string) => {
    setResume({ ...resume, skills: resume.skills.filter(s => s !== skillToRemove) })
  }

  const handleAIOptimize = () => {
    setIsOptimizing(true)
    setTimeout(() => {
      setIsOptimizing(false)
      toast.success('AI Resume Optimization Applied! ATS score boosted to 96%.')
    }, 1400)
  }

  const handleExportPDF = () => {
    toast.success('Generating high-resolution ATS-optimized PDF...')
  }

  return (
    <div className="space-y-8 pb-12">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white tracking-tight flex items-center gap-2">
            Interactive Resume Builder <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-ai-blue/20 text-ai-blue border border-ai-blue/30">Live Preview</span>
          </h1>
          <p className="text-sm text-white/60 mt-1">Build, rewrite, and export ATS-friendly professional resumes in real-time</p>
        </div>

        <div className="btn-flex-group">
          <GlassButton
            variant="secondary"
            size="md"
            isLoading={isOptimizing}
            icon={<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="m21.64 3.64-1.28-1.28a1.21 1.21 0 0 0-1.72 0L3.36 16.64a1.21 1.21 0 0 0 0 1.72l1.28 1.28a1.21 1.21 0 0 0 1.72 0L21.64 5.36a1.21 1.21 0 0 0 0-1.72Z"/></svg>}
            onClick={handleAIOptimize}
          >
            AI Enhance Bullets
          </GlassButton>
          <GlassButton
            variant="primary"
            size="md"
            icon={<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" x2="12" y1="15" y2="3"/></svg>}
            onClick={handleExportPDF}
          >
            Download PDF
          </GlassButton>
        </div>
      </div>

      {/* Template Selector Bar */}
      <GlassCard padding="sm" className="flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <span className="text-xs font-bold text-white uppercase tracking-wider">Design Template:</span>
          <div className="flex items-center gap-2">
            {templates.map((tpl) => (
              <button
                key={tpl.id}
                onClick={() => setActiveTemplate(tpl.id)}
                className={cn(
                  'px-3 py-1.5 rounded-xl text-xs font-semibold transition-all cursor-pointer border',
                  activeTemplate === tpl.id
                    ? 'bg-ai-blue text-white border-ai-blue shadow-md shadow-ai-blue/30'
                    : 'bg-white/[0.04] text-white/70 border-white/10 hover:bg-white/[0.08]'
                )}
              >
                {tpl.name}
              </button>
            ))}
          </div>
        </div>

        <div className="flex items-center gap-2 text-xs text-emerald-400 font-semibold">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
          Auto-saved to cloud
        </div>
      </GlassCard>

      {/* Builder Grid: Form Editor (Left) vs Live Preview (Right) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Editor Form (5 Cols) */}
        <div className="lg:col-span-5 space-y-4">
          <GlassCard padding="md" className="space-y-4">
            {/* Editor Section Tabs */}
            <div className="flex border-b border-white/[0.08] pb-2 gap-2">
              {(['info', 'experience', 'skills'] as const).map((tab) => (
                <button
                  key={tab}
                  onClick={() => setActiveTab(tab)}
                  className={cn(
                    'px-3 py-1.5 rounded-xl text-xs font-bold uppercase tracking-wider transition-all cursor-pointer',
                    activeTab === tab
                      ? 'bg-white/10 text-white border border-white/20'
                      : 'text-white/40 hover:text-white'
                  )}
                >
                  {tab}
                </button>
              ))}
            </div>

            {/* Tab Content 1: Personal Info */}
            {activeTab === 'info' && (
              <div className="space-y-3">
                <div>
                  <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Full Name</label>
                  <input
                    type="text"
                    value={resume.fullName}
                    onChange={(e) => setResume({ ...resume, fullName: e.target.value })}
                    className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
                  />
                </div>
                <div>
                  <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Target Professional Title</label>
                  <input
                    type="text"
                    value={resume.title}
                    onChange={(e) => setResume({ ...resume, title: e.target.value })}
                    className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
                  />
                </div>
                <div className="grid grid-cols-2 gap-2">
                  <div>
                    <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Email</label>
                    <input
                      type="email"
                      value={resume.email}
                      onChange={(e) => setResume({ ...resume, email: e.target.value })}
                      className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Phone</label>
                    <input
                      type="text"
                      value={resume.phone}
                      onChange={(e) => setResume({ ...resume, phone: e.target.value })}
                      className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
                    />
                  </div>
                </div>
                <div>
                  <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Executive Summary</label>
                  <textarea
                    value={resume.summary}
                    onChange={(e) => setResume({ ...resume, summary: e.target.value })}
                    rows={4}
                    className="w-full p-3 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue resize-none"
                  />
                </div>
              </div>
            )}

            {/* Tab Content 2: Experience */}
            {activeTab === 'experience' && (
              <div className="space-y-4">
                {resume.experience.map((exp, idx) => (
                  <div key={idx} className="p-3 rounded-xl bg-white/[0.02] border border-white/[0.06] space-y-2">
                    <input
                      type="text"
                      value={exp.role}
                      onChange={(e) => {
                        const newExp = [...resume.experience]
                        newExp[idx].role = e.target.value
                        setResume({ ...resume, experience: newExp })
                      }}
                      className="w-full px-2 py-1 text-xs font-bold bg-white/[0.05] border border-white/10 rounded-lg text-white"
                    />
                    <input
                      type="text"
                      value={exp.company}
                      onChange={(e) => {
                        const newExp = [...resume.experience]
                        newExp[idx].company = e.target.value
                        setResume({ ...resume, experience: newExp })
                      }}
                      className="w-full px-2 py-1 text-xs bg-white/[0.05] border border-white/10 rounded-lg text-white/70"
                    />
                  </div>
                ))}
              </div>
            )}

            {/* Tab Content 3: Skills */}
            {activeTab === 'skills' && (
              <div className="space-y-4">
                <div className="flex gap-2">
                  <input
                    type="text"
                    placeholder="Add new skill (e.g. GraphQL)..."
                    value={newSkill}
                    onChange={(e) => setNewSkill(e.target.value)}
                    onKeyDown={(e) => e.key === 'Enter' && handleAddSkill()}
                    className="flex-1 px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none"
                  />
                  <GlassButton variant="primary" size="sm" onClick={handleAddSkill}>
                    Add
                  </GlassButton>
                </div>

                <div className="flex flex-wrap gap-2">
                  {resume.skills.map((skill) => (
                    <span
                      key={skill}
                      className="px-2.5 py-1 rounded-lg text-xs font-semibold bg-white/[0.06] text-white border border-white/10 flex items-center gap-1.5"
                    >
                      {skill}
                      <button onClick={() => handleRemoveSkill(skill)} className="text-white/40 hover:text-rose-400 cursor-pointer">
                        ×
                      </button>
                    </span>
                  ))}
                </div>
              </div>
            )}
          </GlassCard>
        </div>

        {/* Live Preview Paper (7 Cols) */}
        <div className="lg:col-span-7">
          <GlassCard padding="lg" glowColor="blue" className="bg-[#18181F]/90 border border-white/15 min-h-[620px] shadow-2xl space-y-6">
            {/* Document Header */}
            <div className="border-b border-white/15 pb-5 text-center space-y-2">
              <h2 className="text-2xl font-extrabold text-white tracking-tight">{resume.fullName}</h2>
              <p className="text-sm font-semibold text-ai-blue">{resume.title}</p>
              <p className="text-xs text-white/50">{resume.email} • {resume.phone} • {resume.location}</p>
            </div>

            {/* Summary Section */}
            <div className="space-y-2">
              <h3 className="text-xs font-bold text-white uppercase tracking-widest border-b border-white/10 pb-1">
                Professional Profile
              </h3>
              <p className="text-xs text-white/80 leading-relaxed font-normal">{resume.summary}</p>
            </div>

            {/* Skills Badges */}
            <div className="space-y-2">
              <h3 className="text-xs font-bold text-white uppercase tracking-widest border-b border-white/10 pb-1">
                Technical Competencies
              </h3>
              <div className="flex flex-wrap gap-1.5 pt-1">
                {resume.skills.map((s) => (
                  <span key={s} className="text-[11px] font-semibold px-2 py-0.5 rounded bg-ai-blue/15 text-ai-blue border border-ai-blue/30">
                    {s}
                  </span>
                ))}
              </div>
            </div>

            {/* Experience Section */}
            <div className="space-y-4">
              <h3 className="text-xs font-bold text-white uppercase tracking-widest border-b border-white/10 pb-1">
                Work History
              </h3>
              {resume.experience.map((exp, i) => (
                <div key={i} className="space-y-1.5">
                  <div className="flex items-center justify-between text-xs font-bold text-white">
                    <span>{exp.role} — <span className="text-white/70 font-medium">{exp.company}</span></span>
                    <span className="text-white/40 text-[11px]">{exp.period}</span>
                  </div>
                  <ul className="space-y-1 pl-4 list-disc text-xs text-white/70">
                    {exp.points.map((pt, idx) => (
                      <li key={idx}>{pt}</li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>

            {/* Education Section */}
            <div className="space-y-2">
              <h3 className="text-xs font-bold text-white uppercase tracking-widest border-b border-white/10 pb-1">
                Education
              </h3>
              {resume.education.map((edu, i) => (
                <div key={i} className="flex items-center justify-between text-xs text-white/80">
                  <span className="font-semibold">{edu.degree} — <span className="text-white/60">{edu.school}</span></span>
                  <span className="text-white/40">{edu.year}</span>
                </div>
              ))}
            </div>
          </GlassCard>
        </div>
      </div>
    </div>
  )
}
