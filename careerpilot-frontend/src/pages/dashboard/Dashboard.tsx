import { useState } from 'react'
import { motion } from 'framer-motion'
import { useNavigate } from 'react-router-dom'
import { GlassCard } from '@/components/ui/glass-card'
import { GlassButton } from '@/components/ui/glass-button'
import { cn } from '@/lib/utils'

const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: { staggerChildren: 0.05 }
  }
}

const itemVariants = {
  hidden: { opacity: 0, y: 15 },
  visible: { opacity: 1, y: 0 }
}

const statCards = [
  { label: 'ATS Score', value: '88%', change: '+12%', trend: 'up', color: 'blue', desc: 'Top 5% candidate match' },
  { label: 'Resume Rating', value: '94/100', change: '+6%', trend: 'up', color: 'emerald', desc: 'Optimized formatting' },
  { label: 'Interview Readiness', value: '82%', change: '+18%', trend: 'up', color: 'amber', desc: '3 mock interviews done' },
  { label: 'Learning Progress', value: '75%', change: '+20%', trend: 'up', color: 'purple', desc: '12 / 16 skills mastered' },
  { label: 'Applications Sent', value: '28', change: '+8 this week', trend: 'up', color: 'blue', desc: '4 interviews scheduled' },
  { label: 'Job Matches', value: '14', change: 'New today', trend: 'up', color: 'emerald', desc: '90%+ match percentage' },
]

const recentActivities = [
  { action: 'Resume analyzed with AI', detail: 'Senior_FullStack_Resume.pdf', time: '10 mins ago', badge: 'ATS Score 88%', badgeColor: 'bg-ai-blue/20 text-ai-blue border-ai-blue/30' },
  { action: 'AI Cover Letter generated', detail: 'Target Role: Lead React Developer at TechCorp', time: '1 hour ago', badge: 'Ready to send', badgeColor: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30' },
  { action: 'Mock Voice Interview completed', detail: 'System Architecture & Behavioral Round', time: 'Yesterday', badge: 'Score 84/100', badgeColor: 'bg-amber-500/20 text-amber-400 border-amber-500/30' },
  { action: 'Skill Roadmap milestone unlocked', detail: 'GraphQL & Microservices Architecture', time: '2 days ago', badge: 'Completed', badgeColor: 'bg-purple-500/20 text-purple-400 border-purple-500/30' },
]

const recommendedJobs = [
  { title: 'Senior AI Frontend Engineer', company: 'Nexus AI', location: 'Remote (US)', salary: '$140k - $170k', match: '96%', tags: ['React', 'TypeScript', 'Tailwind', 'AI API'] },
  { title: 'Full Stack Staff Developer', company: 'Innovate Labs', location: 'Hybrid (San Francisco)', salary: '$160k - $195k', match: '92%', tags: ['FastAPI', 'Python', 'React', 'PostgreSQL'] },
  { title: 'Principal Software Architect', company: 'CloudScale', location: 'Remote', salary: '$180k - $220k', match: '89%', tags: ['Docker', 'AWS', 'System Design', 'CI/CD'] },
]

export function Dashboard() {
  const navigate = useNavigate()
  const [selectedTimeframe, setSelectedTimeframe] = useState<'week' | 'month' | 'year'>('week')

  return (
    <motion.div
      variants={containerVariants}
      initial="hidden"
      animate="visible"
      className="space-y-8 pb-10"
    >
      {/* Header & Quick Action Group */}
      <motion.div variants={itemVariants} className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-3xl font-bold text-white tracking-tight">Welcome back, Admin 👋</h1>
            <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-ai-blue/10 text-ai-blue border border-ai-blue/20">
              Pro Account
            </span>
          </div>
          <p className="text-white/60 text-sm mt-1">Here is your automated career intelligence overview</p>
        </div>

        {/* Non-overlapping Glass Buttons */}
        <div className="btn-flex-group">
          <GlassButton
            variant="primary"
            size="md"
            icon={<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M12 5v14M5 12h14"/></svg>}
            onClick={() => navigate('/resume-builder')}
          >
            Create Resume
          </GlassButton>
          <GlassButton
            variant="secondary"
            size="md"
            icon={<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>}
            onClick={() => navigate('/ats')}
          >
            Run ATS Check
          </GlassButton>
          <GlassButton
            variant="outline"
            size="md"
            icon={<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>}
            onClick={() => navigate('/mock-interview')}
          >
            Start Interview
          </GlassButton>
        </div>
      </motion.div>

      {/* Top Metrics Cards Grid */}
      <motion.div variants={itemVariants} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        {statCards.map((stat) => (
          <GlassCard key={stat.label} padding="sm" glowColor={stat.color as any} className="flex flex-col justify-between">
            <div>
              <p className="text-xs font-semibold text-white/50">{stat.label}</p>
              <div className="flex items-baseline justify-between mt-2">
                <span className="text-2xl font-extrabold text-white tracking-tight">{stat.value}</span>
                <span className="text-[11px] font-bold text-emerald-400 bg-emerald-500/10 px-1.5 py-0.5 rounded border border-emerald-500/20">
                  {stat.change}
                </span>
              </div>
            </div>
            <p className="text-[11px] text-white/40 mt-3 font-medium truncate">{stat.desc}</p>
          </GlassCard>
        ))}
      </motion.div>

      {/* Main Grid: Career Analytics & Recommended Jobs */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column (2 Cols wide) */}
        <motion.div variants={itemVariants} className="lg:col-span-2 space-y-6">
          {/* Recommended Jobs */}
          <GlassCard padding="md">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-white/[0.08]">
              <div>
                <h3 className="text-lg font-bold text-white tracking-tight">AI Recommended Job Matches</h3>
                <p className="text-xs text-white/50">Tailored to your current skills and target compensation</p>
              </div>
              <GlassButton variant="ghost" size="sm" onClick={() => navigate('/job-matching')}>
                View All Matches →
              </GlassButton>
            </div>

            <div className="space-y-4 mt-4">
              {recommendedJobs.map((job) => (
                <div key={job.title} className="p-4 rounded-xl bg-white/[0.02] border border-white/[0.06] hover:border-ai-blue/30 transition-all flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <h4 className="text-sm font-bold text-white hover:text-ai-blue transition-colors cursor-pointer" onClick={() => navigate('/job-matching')}>
                        {job.title}
                      </h4>
                      <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
                        {job.match} Match
                      </span>
                    </div>
                    <p className="text-xs text-white/60">{job.company} • {job.location} • <span className="text-white/80 font-medium">{job.salary}</span></p>
                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {job.tags.map((tag) => (
                        <span key={tag} className="text-[10px] px-2 py-0.5 rounded-md bg-white/[0.05] text-white/70 border border-white/[0.06]">
                          {tag}
                        </span>
                      ))}
                    </div>
                  </div>
                  <GlassButton variant="secondary" size="sm" onClick={() => navigate('/job-matching')}>
                    Apply Now
                  </GlassButton>
                </div>
              ))}
            </div>
          </GlassCard>

          {/* Activity Feed */}
          <GlassCard padding="md">
            <div className="flex items-center justify-between pb-4 border-b border-white/[0.08]">
              <h3 className="text-lg font-bold text-white tracking-tight">Recent AI Activity</h3>
              <span className="text-xs text-white/40">Real-time log</span>
            </div>
            <div className="space-y-3 mt-4">
              {recentActivities.map((act, i) => (
                <div key={i} className="p-3 rounded-xl bg-white/[0.02] border border-white/[0.04] flex items-center justify-between gap-4">
                  <div className="flex items-center gap-3">
                    <div className="w-2 h-2 rounded-full bg-ai-blue shrink-0" />
                    <div>
                      <p className="text-xs font-semibold text-white">{act.action}</p>
                      <p className="text-[11px] text-white/50">{act.detail}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3 shrink-0">
                    <span className={cn('text-[10px] font-semibold px-2 py-0.5 rounded border', act.badgeColor)}>
                      {act.badge}
                    </span>
                    <span className="text-[11px] text-white/40 hidden sm:inline">{act.time}</span>
                  </div>
                </div>
              ))}
            </div>
          </GlassCard>
        </motion.div>

        {/* Right Column (1 Col wide) */}
        <motion.div variants={itemVariants} className="space-y-6">
          {/* Quick AI Advisor */}
          <GlassCard padding="md" glowColor="blue">
            <div className="flex items-center gap-3 pb-3 border-b border-white/[0.08]">
              <div className="w-9 h-9 rounded-xl bg-ai-blue/20 flex items-center justify-center text-ai-blue shrink-0 border border-ai-blue/30">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/><path d="M15 2v2"/><path d="M9 2v2"/></svg>
              </div>
              <div>
                <h4 className="text-sm font-bold text-white">AI Career Coach</h4>
                <p className="text-[11px] text-white/50">Next recommended action</p>
              </div>
            </div>
            <div className="mt-4 p-3 rounded-xl bg-ai-blue/10 border border-ai-blue/20">
              <p className="text-xs text-white/90 leading-relaxed font-medium">
                "Adding **GraphQL API Optimization** to your skills section will increase your job match accuracy for 4 new open positions!"
              </p>
            </div>
            <div className="mt-4">
              <GlassButton variant="primary" size="sm" className="w-full" onClick={() => navigate('/career-coach')}>
                Ask AI Assistant →
              </GlassButton>
            </div>
          </GlassCard>

          {/* Quick Navigation Cards */}
          <GlassCard padding="md">
            <h4 className="text-xs font-bold uppercase tracking-wider text-white/40 mb-3">Quick Workspaces</h4>
            <div className="space-y-2">
              <button onClick={() => navigate('/resume')} className="w-full p-3 rounded-xl bg-white/[0.03] hover:bg-white/[0.07] border border-white/[0.06] text-left transition-all flex items-center justify-between text-xs font-semibold text-white group cursor-pointer">
                <span>📄 Resume Analyzer</span>
                <span className="text-white/40 group-hover:text-ai-blue transition-colors">→</span>
              </button>
              <button onClick={() => navigate('/cover-letter')} className="w-full p-3 rounded-xl bg-white/[0.03] hover:bg-white/[0.07] border border-white/[0.06] text-left transition-all flex items-center justify-between text-xs font-semibold text-white group cursor-pointer">
                <span>📝 Cover Letter Generator</span>
                <span className="text-white/40 group-hover:text-ai-blue transition-colors">→</span>
              </button>
              <button onClick={() => navigate('/learning-roadmap')} className="w-full p-3 rounded-xl bg-white/[0.03] hover:bg-white/[0.07] border border-white/[0.06] text-left transition-all flex items-center justify-between text-xs font-semibold text-white group cursor-pointer">
                <span>🎓 Skill Roadmap</span>
                <span className="text-white/40 group-hover:text-ai-blue transition-colors">→</span>
              </button>
              <button onClick={() => navigate('/analytics')} className="w-full p-3 rounded-xl bg-white/[0.03] hover:bg-white/[0.07] border border-white/[0.06] text-left transition-all flex items-center justify-between text-xs font-semibold text-white group cursor-pointer">
                <span>📊 Career Analytics</span>
                <span className="text-white/40 group-hover:text-ai-blue transition-colors">→</span>
              </button>
            </div>
          </GlassCard>
        </motion.div>
      </div>
    </motion.div>
  )
}
