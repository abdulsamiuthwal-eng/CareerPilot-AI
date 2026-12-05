import { useState } from 'react'
import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/glass-card'
import { GlassButton } from '@/components/ui/glass-button'
import { cn } from '@/lib/utils'
import toast from 'react-hot-toast'

interface NotificationItem {
  id: string
  title: string
  desc: string
  time: string
  unread: boolean
  category: 'ats' | 'interview' | 'job' | 'system'
}

const initialNotifs: NotificationItem[] = [
  { id: '1', title: 'ATS Score Boosted', desc: 'Your resume ATS compatibility score reached 88% for Senior roles.', time: '10 mins ago', unread: true, category: 'ats' },
  { id: '2', title: 'New AI Job Match', desc: 'Nexus AI Solutions posted a Senior AI Frontend role matching your stack.', time: '1 hour ago', unread: true, category: 'job' },
  { id: '3', title: 'Mock Interview Scheduled', desc: 'AI Technical Architecture mock round ready for practice.', time: '3 hours ago', unread: true, category: 'interview' },
  { id: '4', title: 'System Security Update', desc: 'Two-factor authentication and database encryption verified active.', time: '1 day ago', unread: false, category: 'system' },
]

export function NotificationsPage() {
  const [notifs, setNotifs] = useState<NotificationItem[]>(initialNotifs)
  const [filter, setFilter] = useState<'all' | 'unread'>('all')

  const handleMarkAllRead = () => {
    setNotifs(notifs.map(n => ({ ...n, unread: false })))
    toast.success('All notifications marked as read!')
  }

  const handleMarkSingleRead = (id: string) => {
    setNotifs(notifs.map(n => n.id === id ? { ...n, unread: false } : n))
  }

  const filteredNotifs = notifs.filter(n => filter === 'all' || (filter === 'unread' && n.unread))

  return (
    <div className="space-y-8 pb-12 max-w-4xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white tracking-tight flex items-center gap-2">
            Notification Inbox <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-ai-blue/20 text-ai-blue border border-ai-blue/30">{notifs.filter(n => n.unread).length} Unread</span>
          </h1>
          <p className="text-sm text-white/60 mt-1">Real-time alerts, system updates, and career milestone notifications</p>
        </div>

        <div className="btn-flex-group">
          <GlassButton variant="secondary" size="md" onClick={handleMarkAllRead}>
            Mark All Read ✓
          </GlassButton>
        </div>
      </div>

      {/* Filter Selector */}
      <GlassCard padding="sm" className="flex items-center gap-2">
        {(['all', 'unread'] as const).map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={cn(
              'px-3 py-1.5 rounded-xl text-xs font-bold uppercase tracking-wider border transition-all cursor-pointer capitalize',
              filter === f
                ? 'bg-ai-blue text-white border-ai-blue shadow-md shadow-ai-blue/30'
                : 'bg-white/[0.04] text-white/60 border-white/10 hover:bg-white/[0.08]'
            )}
          >
            {f} Notifications
          </button>
        ))}
      </GlassCard>

      {/* Notifications List */}
      <div className="space-y-3">
        {filteredNotifs.length === 0 ? (
          <GlassCard padding="lg" className="text-center py-12">
            <p className="text-xs text-white/40 italic">No unread notifications.</p>
          </GlassCard>
        ) : (
          filteredNotifs.map((n) => (
            <GlassCard
              key={n.id}
              padding="md"
              glowColor={n.unread ? 'blue' : 'none'}
              className={cn(
                'transition-all cursor-pointer border',
                n.unread ? 'bg-ai-blue/10 border-ai-blue/30' : 'bg-white/[0.02] border-white/[0.06]'
              )}
              onClick={() => handleMarkSingleRead(n.id)}
            >
              <div className="flex items-start gap-4">
                <div className="w-10 h-10 rounded-xl bg-ai-blue/20 text-ai-blue flex items-center justify-center border border-ai-blue/30 shrink-0">
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/></svg>
                </div>

                <div className="flex-1 min-w-0 space-y-1">
                  <div className="flex items-center justify-between">
                    <h4 className="text-xs font-bold text-white flex items-center gap-2">
                      {n.title}
                      {n.unread && <span className="w-2 h-2 rounded-full bg-ai-blue" />}
                    </h4>
                    <span className="text-[10px] text-white/40">{n.time}</span>
                  </div>
                  <p className="text-xs text-white/70 leading-relaxed">{n.desc}</p>
                </div>
              </div>
            </GlassCard>
          ))
        )}
      </div>
    </div>
  )
}
