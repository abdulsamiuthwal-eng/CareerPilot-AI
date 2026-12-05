import { useState } from 'react'
import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/glass-card'
import { GlassButton } from '@/components/ui/glass-button'
import { cn } from '@/lib/utils'
import toast from 'react-hot-toast'

export function SettingsPage() {
  const [activeTab, setActiveTab] = useState<'account' | 'security' | 'notifications' | 'api'>('account')
  const [twoFactor, setTwoFactor] = useState(true)
  const [emailAlerts, setEmailAlerts] = useState(true)
  const [themeMode, setThemeMode] = useState<'dark' | 'glass'>('dark')
  const [isSaving, setIsSaving] = useState(false)

  const handleSaveSettings = () => {
    setIsSaving(true)
    setTimeout(() => {
      setIsSaving(false)
      toast.success('Settings and security preferences saved!')
    }, 1000)
  }

  return (
    <div className="space-y-8 pb-12 max-w-5xl mx-auto">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white tracking-tight flex items-center gap-2">
            System & Account Settings <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-ai-blue/20 text-ai-blue border border-ai-blue/30">Encrypted</span>
          </h1>
          <p className="text-sm text-white/60 mt-1">Configure user credentials, security keys, notifications, and visual themes</p>
        </div>

        <div className="btn-flex-group">
          <GlassButton variant="primary" size="md" isLoading={isSaving} onClick={handleSaveSettings}>
            Save Preferences
          </GlassButton>
        </div>
      </div>

      {/* Settings Navigation Tabs */}
      <GlassCard padding="sm" className="flex items-center gap-2">
        {(['account', 'security', 'notifications', 'api'] as const).map((t) => (
          <button
            key={t}
            onClick={() => setActiveTab(t)}
            className={cn(
              'px-4 py-2 rounded-xl text-xs font-bold uppercase tracking-wider border transition-all cursor-pointer capitalize',
              activeTab === t
                ? 'bg-ai-blue text-white border-ai-blue shadow-md shadow-ai-blue/30'
                : 'bg-white/[0.04] text-white/60 border-white/10 hover:bg-white/[0.08]'
            )}
          >
            {t} Settings
          </button>
        ))}
      </GlassCard>

      {/* Main Settings Card Content */}
      <GlassCard padding="lg" glowColor="blue" className="space-y-6">
        {activeTab === 'account' && (
          <div className="space-y-4">
            <h3 className="text-sm font-bold text-white uppercase tracking-wider border-b border-white/[0.08] pb-3">
              Account Credentials & Details
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Display Name</label>
                <input
                  type="text"
                  defaultValue="Admin User"
                  className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
                />
              </div>

              <div>
                <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Primary Email</label>
                <input
                  type="email"
                  defaultValue="admin@careerpilot.ai"
                  className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
                />
              </div>
            </div>
          </div>
        )}

        {activeTab === 'security' && (
          <div className="space-y-6">
            <h3 className="text-sm font-bold text-white uppercase tracking-wider border-b border-white/[0.08] pb-3">
              Security & Authentication
            </h3>

            <div className="p-4 rounded-xl bg-white/[0.02] border border-white/[0.06] flex items-center justify-between">
              <div>
                <h4 className="text-xs font-bold text-white">Two-Factor Authentication (2FA)</h4>
                <p className="text-[11px] text-white/50 mt-0.5">Require TOTP authenticator code on login</p>
              </div>

              <button
                onClick={() => {
                  setTwoFactor(!twoFactor)
                  toast.success(twoFactor ? '2FA Disabled' : '2FA Enabled')
                }}
                className={cn(
                  'w-12 h-6 rounded-full transition-colors p-1 cursor-pointer flex items-center',
                  twoFactor ? 'bg-emerald-500 justify-end' : 'bg-white/20 justify-start'
                )}
              >
                <div className="w-4 h-4 rounded-full bg-white shadow-md" />
              </button>
            </div>

            <div className="space-y-3">
              <h4 className="text-xs font-bold text-white uppercase tracking-wider">Change Password</h4>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <input
                  type="password"
                  placeholder="New Password"
                  className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
                />
                <input
                  type="password"
                  placeholder="Confirm New Password"
                  className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
                />
              </div>
            </div>
          </div>
        )}

        {activeTab === 'notifications' && (
          <div className="space-y-4">
            <h3 className="text-sm font-bold text-white uppercase tracking-wider border-b border-white/[0.08] pb-3">
              Email & In-App Alerts
            </h3>

            <div className="p-4 rounded-xl bg-white/[0.02] border border-white/[0.06] flex items-center justify-between">
              <div>
                <h4 className="text-xs font-bold text-white">Email Digest & Job Alerts</h4>
                <p className="text-[11px] text-white/50 mt-0.5">Receive daily notifications about high-match job openings</p>
              </div>

              <button
                onClick={() => setEmailAlerts(!emailAlerts)}
                className={cn(
                  'w-12 h-6 rounded-full transition-colors p-1 cursor-pointer flex items-center',
                  emailAlerts ? 'bg-ai-blue justify-end' : 'bg-white/20 justify-start'
                )}
              >
                <div className="w-4 h-4 rounded-full bg-white shadow-md" />
              </button>
            </div>
          </div>
        )}

        {activeTab === 'api' && (
          <div className="space-y-4">
            <h3 className="text-sm font-bold text-white uppercase tracking-wider border-b border-white/[0.08] pb-3">
              API Keys & LLM Provider Config
            </h3>

            <div className="space-y-3">
              <div>
                <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Groq / OpenAI API Key</label>
                <input
                  type="password"
                  defaultValue="gsk_live_981249120938129038"
                  className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white font-mono focus:outline-none focus:border-ai-blue"
                />
              </div>
            </div>
          </div>
        )}
      </GlassCard>
    </div>
  )
}
