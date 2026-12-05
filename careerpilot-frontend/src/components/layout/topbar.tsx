import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { cn } from '@/lib/utils'

export function TopBar() {
  const navigate = useNavigate()
  const [notifOpen, setNotifOpen] = useState(false)
  const [profileOpen, setProfileOpen] = useState(false)

  const notifications = [
    { id: '1', title: 'ATS Score Updated', desc: 'Your resume ATS score increased by 12%', time: '2 min ago', unread: true },
    { id: '2', title: 'Interview Reminder', desc: 'Mock interview scheduled for today at 3 PM', time: '1 hour ago', unread: true },
    { id: '3', title: 'Resume Analyzed', desc: 'AI finished analyzing your updated resume', time: '3 hours ago', unread: false },
  ]

  return (
    <header className="h-16 border-b border-white/[0.08] bg-[#121215]/80 backdrop-blur-2xl sticky top-0 z-30 shadow-sm">
      <div className="flex items-center justify-between h-full px-6 gap-4">
        {/* Quick Search Trigger */}
        <div className="flex items-center gap-4 flex-1">
          <motion.button
            whileTap={{ scale: 0.98 }}
            onClick={() => navigate('/documents')}
            className="relative flex items-center gap-3 h-10 px-4 bg-white/[0.04] border border-white/[0.08] rounded-xl text-white/40 hover:text-white hover:border-ai-blue/40 transition-all w-full max-w-md cursor-pointer"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>
            </svg>
            <span className="text-xs font-medium">Search resumes, jobs, AI insights...</span>
            <span className="ml-auto text-[10px] px-2 py-0.5 rounded-md bg-white/[0.08] text-white/60 font-mono">⌘K</span>
          </motion.button>

          {/* System Status Pill */}
          <div className="hidden lg:flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-[11px] font-semibold">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
            <span>AI System Online</span>
          </div>
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-3">
          {/* Notifications Toggle */}
          <div className="relative">
            <motion.button
              whileTap={{ scale: 0.95 }}
              onClick={() => setNotifOpen(!notifOpen)}
              className="relative h-9 w-9 rounded-xl bg-white/[0.04] border border-white/[0.08] flex items-center justify-center text-white/70 hover:text-white hover:bg-white/[0.08] transition-all cursor-pointer"
              title="Notifications"
            >
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>
              </svg>
              <span className="absolute -top-1 -right-1 w-4 h-4 rounded-full bg-ai-blue text-[9px] font-bold text-white flex items-center justify-center shadow-lg shadow-ai-blue/50">3</span>
            </motion.button>

            {/* Notifications Dropdown */}
            <AnimatePresence>
              {notifOpen && (
                <motion.div
                  initial={{ opacity: 0, y: 8, scale: 0.96 }}
                  animate={{ opacity: 1, y: 0, scale: 1 }}
                  exit={{ opacity: 0, y: 8, scale: 0.96 }}
                  className="absolute right-0 mt-2 w-80 rounded-2xl bg-[#1A1A20] border border-white/10 shadow-2xl p-4 z-50 backdrop-blur-2xl"
                >
                  <div className="flex items-center justify-between pb-3 border-b border-white/[0.08]">
                    <h4 className="text-xs font-bold text-white uppercase tracking-wider">Notifications</h4>
                    <button
                      onClick={() => navigate('/notifications')}
                      className="text-[11px] text-ai-blue hover:underline cursor-pointer"
                    >
                      View All
                    </button>
                  </div>
                  <div className="space-y-2 mt-3 max-h-64 overflow-y-auto scrollbar-custom">
                    {notifications.map((n) => (
                      <div key={n.id} className="p-2.5 rounded-xl bg-white/[0.03] hover:bg-white/[0.06] transition-all border border-white/[0.04]">
                        <div className="flex items-center justify-between">
                          <p className="text-xs font-semibold text-white">{n.title}</p>
                          <span className="text-[10px] text-white/40">{n.time}</span>
                        </div>
                        <p className="text-[11px] text-white/60 mt-1 leading-snug">{n.desc}</p>
                      </div>
                    ))}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          {/* Help Center Shortcut */}
          <motion.button
            whileTap={{ scale: 0.95 }}
            onClick={() => navigate('/help-center')}
            className="h-9 w-9 rounded-xl bg-white/[0.04] border border-white/[0.08] flex items-center justify-center text-white/70 hover:text-white hover:bg-white/[0.08] transition-all cursor-pointer"
            title="Help Center"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>
            </svg>
          </motion.button>

          <div className="w-px h-6 bg-white/10 mx-1" />

          {/* Profile Menu Trigger */}
          <div className="relative">
            <motion.button
              whileTap={{ scale: 0.95 }}
              onClick={() => setProfileOpen(!profileOpen)}
              className="flex items-center gap-3 h-10 px-2.5 rounded-xl hover:bg-white/[0.06] transition-all cursor-pointer border border-transparent hover:border-white/10"
            >
              <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-ai-blue to-purple-600 flex items-center justify-center shadow-md shadow-ai-blue/20 shrink-0">
                <span className="text-xs font-bold text-white">AU</span>
              </div>
              <div className="hidden sm:block text-left">
                <p className="text-xs font-semibold text-white leading-tight">Admin User</p>
                <p className="text-[10px] text-ai-blue font-medium leading-tight">Super Admin</p>
              </div>
            </motion.button>

            {/* Profile Dropdown */}
            <AnimatePresence>
              {profileOpen && (
                <motion.div
                  initial={{ opacity: 0, y: 8, scale: 0.96 }}
                  animate={{ opacity: 1, y: 0, scale: 1 }}
                  exit={{ opacity: 0, y: 8, scale: 0.96 }}
                  className="absolute right-0 mt-2 w-56 rounded-2xl bg-[#1A1A20] border border-white/10 shadow-2xl p-2 z-50 backdrop-blur-2xl space-y-1"
                >
                  <button
                    onClick={() => { navigate('/profile'); setProfileOpen(false); }}
                    className="w-full text-left px-3 py-2 text-xs font-medium text-white/80 hover:text-white hover:bg-white/[0.06] rounded-xl transition-all flex items-center gap-2 cursor-pointer"
                  >
                    <span>User Profile</span>
                  </button>
                  <button
                    onClick={() => { navigate('/settings'); setProfileOpen(false); }}
                    className="w-full text-left px-3 py-2 text-xs font-medium text-white/80 hover:text-white hover:bg-white/[0.06] rounded-xl transition-all flex items-center gap-2 cursor-pointer"
                  >
                    <span>Account Settings</span>
                  </button>
                  <div className="h-px bg-white/10 my-1" />
                  <button
                    onClick={() => { navigate('/login'); setProfileOpen(false); }}
                    className="w-full text-left px-3 py-2 text-xs font-medium text-rose-400 hover:bg-rose-500/10 rounded-xl transition-all flex items-center gap-2 cursor-pointer"
                  >
                    <span>Sign Out</span>
                  </button>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </div>
      </div>
    </header>
  )
}
