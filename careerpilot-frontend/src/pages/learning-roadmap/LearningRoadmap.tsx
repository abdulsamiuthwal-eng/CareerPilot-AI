import { useState } from 'react'
import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/glass-card'
import { GlassButton } from '@/components/ui/glass-button'
import { cn } from '@/lib/utils'
import toast from 'react-hot-toast'

interface Milestone {
  week: number
  title: string
  topics: string[]
  completed: boolean
}

const mockMilestones: Milestone[] = [
  { week: 1, title: 'React 19 Concurrent Features & Server Actions', topics: ['useActionState', 'React Compiler', 'Optimistic UI'], completed: true },
  { week: 2, title: 'TypeScript 5.4 Advanced Generic Types', topics: ['Conditional Types', 'Type Guards', 'Template Literals'], completed: true },
  { week: 3, title: 'FastAPI & Async PostgreSQL Integration', topics: ['SQLAlchemy 2.0 Async', 'Alembic Migrations', 'Pydantic V2'], completed: true },
  { week: 4, title: 'Generative AI API & Streaming Integrations', topics: ['LLM Function Calling', 'Structured JSON Output', 'WebSockets'], completed: false },
  { week: 5, title: 'Microservices & Redis Caching', topics: ['Distributed Caching', 'Rate Limiting', 'Pub/Sub Queues'], completed: false },
]

export function LearningRoadmapPage() {
  const [targetRole, setTargetRole] = useState('Senior Full Stack AI Developer')
  const [milestones, setMilestones] = useState<Milestone[]>(mockMilestones)
  const [isGenerating, setIsGenerating] = useState(false)

  const toggleMilestone = (idx: number) => {
    const updated = [...milestones]
    updated[idx].completed = !updated[idx].completed
    setMilestones(updated)
    toast.success(`Milestone "${updated[idx].title}" status updated!`)
  }

  const handleGenerateNew = () => {
    setIsGenerating(true)
    setTimeout(() => {
      setIsGenerating(false)
      toast.success(`New 8-Week Custom Skill Roadmap generated for ${targetRole}!`)
    }, 1400)
  }

  const completedCount = milestones.filter(m => m.completed).length
  const progressPercent = Math.round((completedCount / milestones.length) * 100)

  return (
    <div className="space-y-8 pb-12">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white tracking-tight flex items-center gap-2">
            Skill & Career Roadmap <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-purple-500/20 text-purple-400 border border-purple-500/30">AI Curated</span>
          </h1>
          <p className="text-sm text-white/60 mt-1">Step-by-step technical learning path customized for your career progression</p>
        </div>

        <div className="btn-flex-group">
          <GlassButton
            variant="primary"
            size="md"
            isLoading={isGenerating}
            onClick={handleGenerateNew}
          >
            Generate Custom Roadmap
          </GlassButton>
        </div>
      </div>

      {/* Progress Bar Header */}
      <GlassCard padding="md" glowColor="purple" className="space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-sm font-bold text-white uppercase tracking-wider">Target Role Path: {targetRole}</h3>
            <p className="text-xs text-white/50">{completedCount} of {milestones.length} milestones completed</p>
          </div>
          <span className="text-2xl font-extrabold text-purple-400">{progressPercent}%</span>
        </div>

        <div className="h-2 w-full bg-white/10 rounded-full overflow-hidden">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${progressPercent}%` }}
            transition={{ duration: 0.8, ease: 'easeOut' }}
            className="h-full bg-gradient-to-r from-ai-blue via-purple-500 to-emerald-400 rounded-full"
          />
        </div>
      </GlassCard>

      {/* Milestones Skill Tree List */}
      <div className="space-y-4">
        <h3 className="text-sm font-bold text-white uppercase tracking-wider">Milestone Modules</h3>
        {milestones.map((m, idx) => (
          <GlassCard
            key={m.week}
            padding="md"
            className={cn(
              'transition-all border',
              m.completed ? 'border-emerald-500/30 bg-emerald-500/5' : 'border-white/10 hover:border-purple-500/30'
            )}
          >
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="flex items-start gap-4">
                <button
                  onClick={() => toggleMilestone(idx)}
                  className={cn(
                    'w-8 h-8 rounded-xl flex items-center justify-center font-bold text-xs shrink-0 transition-all cursor-pointer border',
                    m.completed
                      ? 'bg-emerald-500 text-white border-emerald-400 shadow-md shadow-emerald-500/30'
                      : 'bg-white/10 text-white/50 border-white/20 hover:border-white'
                  )}
                >
                  {m.completed ? '✓' : `W${m.week}`}
                </button>
                <div>
                  <h4 className={cn('text-sm font-bold text-white', m.completed && 'line-through opacity-70')}>
                    Week {m.week}: {m.title}
                  </h4>
                  <div className="flex flex-wrap gap-1.5 mt-2">
                    {m.topics.map((t) => (
                      <span key={t} className="text-[10px] px-2 py-0.5 rounded bg-white/[0.05] text-white/70 border border-white/10">
                        {t}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              <GlassButton
                variant={m.completed ? 'secondary' : 'outline'}
                size="sm"
                onClick={() => toggleMilestone(idx)}
              >
                {m.completed ? 'Mark Incomplete' : 'Mark Completed ✓'}
              </GlassButton>
            </div>
          </GlassCard>
        ))}
      </div>
    </div>
  )
}
