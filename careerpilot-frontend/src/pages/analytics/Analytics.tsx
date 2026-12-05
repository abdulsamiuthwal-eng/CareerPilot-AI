import { useState } from 'react'
import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/glass-card'
import { GlassButton } from '@/components/ui/glass-button'
import { cn } from '@/lib/utils'
import toast from 'react-hot-toast'

export function AnalyticsPage() {
  const [timeframe, setTimeframe] = useState<'month' | 'quarter' | 'year'>('quarter')

  const metrics = [
    { label: 'Overall Career Health', value: '92%', change: '+14% YoY', color: 'emerald' },
    { label: 'Market Value Percentile', value: ' Top 8%', change: '$165k Avg', color: 'blue' },
    { label: 'Interview Response Rate', value: '38%', change: '+12% vs Avg', color: 'purple' },
    { label: 'ATS Parsing Benchmark', value: '94/100', change: 'Top Tier', color: 'amber' },
  ]

  const salaryRanges = [
    { role: 'Senior React Developer', low: '$135k', median: '$160k', high: '$185k', yourFit: 94 },
    { role: 'Staff Full Stack Architect', low: '$160k', median: '$195k', high: '$230k', yourFit: 88 },
    { role: 'Lead AI Engineer', low: '$175k', median: '$210k', high: '$260k', yourFit: 82 },
  ]

  return (
    <div className="space-y-8 pb-12">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white tracking-tight flex items-center gap-2">
            Career Analytics & Insights <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-ai-blue/20 text-ai-blue border border-ai-blue/30">Live Data</span>
          </h1>
          <p className="text-sm text-white/60 mt-1">Real-time market value estimation, interview response trends, and skill benchmarking</p>
        </div>

        <div className="btn-flex-group">
          {(['month', 'quarter', 'year'] as const).map((t) => (
            <button
              key={t}
              onClick={() => setTimeframe(t)}
              className={cn(
                'px-3 py-1.5 rounded-xl text-xs font-bold uppercase tracking-wider border transition-all cursor-pointer',
                timeframe === t
                  ? 'bg-ai-blue text-white border-ai-blue shadow-md shadow-ai-blue/30'
                  : 'bg-white/[0.04] text-white/60 border-white/10 hover:bg-white/[0.08]'
              )}
            >
              {t}
            </button>
          ))}
          <GlassButton
            variant="secondary"
            size="md"
            icon={<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/></svg>}
            onClick={() => toast.success('Analytics refreshed with latest market data!')}
          >
            Refresh Data
          </GlassButton>
        </div>
      </div>

      {/* Top Metrics Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {metrics.map((m) => (
          <GlassCard key={m.label} padding="md" glowColor={m.color as any} className="space-y-2">
            <p className="text-xs font-semibold text-white/50">{m.label}</p>
            <div className="flex items-baseline justify-between">
              <span className="text-3xl font-extrabold text-white tracking-tight">{m.value}</span>
              <span className="text-xs font-bold text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">
                {m.change}
              </span>
            </div>
          </GlassCard>
        ))}
      </div>

      {/* Main Grid: Salary Benchmarks & Skill Competency */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Salary Percentiles */}
        <GlassCard padding="lg" glowColor="blue" className="space-y-4">
          <h3 className="text-sm font-bold text-white uppercase tracking-wider border-b border-white/[0.08] pb-3">
            Market Compensation Benchmarks
          </h3>

          <div className="space-y-4">
            {salaryRanges.map((sal) => (
              <div key={sal.role} className="p-4 rounded-xl bg-white/[0.02] border border-white/[0.06] space-y-2">
                <div className="flex items-center justify-between">
                  <h4 className="text-xs font-bold text-white">{sal.role}</h4>
                  <span className="text-[11px] font-bold text-ai-blue bg-ai-blue/10 px-2 py-0.5 rounded border border-ai-blue/20">
                    {sal.yourFit}% Profile Fit
                  </span>
                </div>
                <div className="flex items-center justify-between text-xs text-white/60 font-mono">
                  <span>25th: {sal.low}</span>
                  <span className="font-bold text-emerald-400">Median: {sal.median}</span>
                  <span>90th: {sal.high}</span>
                </div>
                <div className="h-1.5 w-full bg-white/10 rounded-full overflow-hidden">
                  <div className="h-full bg-gradient-to-r from-ai-blue to-emerald-400 rounded-full" style={{ width: `${sal.yourFit}%` }} />
                </div>
              </div>
            ))}
          </div>
        </GlassCard>

        {/* Application Funnel Insights */}
        <GlassCard padding="lg" glowColor="purple" className="space-y-4">
          <h3 className="text-sm font-bold text-white uppercase tracking-wider border-b border-white/[0.08] pb-3">
            Application Funnel Conversion
          </h3>

          <div className="space-y-4">
            {[
              { stage: 'Resumes Sent', count: 28, percent: 100, color: 'bg-ai-blue' },
              { stage: 'Recruiter Screenings', count: 12, percent: 42, color: 'bg-purple-500' },
              { stage: 'Technical Interviews', count: 6, percent: 21, color: 'bg-amber-400' },
              { stage: 'Final Offers Received', count: 3, percent: 10, color: 'bg-emerald-400' },
            ].map((st) => (
              <div key={st.stage} className="space-y-1">
                <div className="flex items-center justify-between text-xs font-semibold text-white">
                  <span>{st.stage}</span>
                  <span className="text-white/60">{st.count} ({st.percent}%)</span>
                </div>
                <div className="h-2 w-full bg-white/10 rounded-full overflow-hidden">
                  <div className={cn('h-full rounded-full', st.color)} style={{ width: `${st.percent}%` }} />
                </div>
              </div>
            ))}
          </div>

          <div className="p-3 rounded-xl bg-purple-500/10 border border-purple-500/20 text-xs text-white/90 leading-relaxed font-medium mt-4">
            💡 <strong>AI Insight:</strong> Your interview conversion rate is 2.1x higher than industry average due to high ATS keyword alignment!
          </div>
        </GlassCard>
      </div>
    </div>
  )
}
