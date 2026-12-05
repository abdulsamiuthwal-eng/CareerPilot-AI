import { useState } from 'react'
import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/glass-card'
import { GlassButton } from '@/components/ui/glass-button'
import { cn } from '@/lib/utils'
import toast from 'react-hot-toast'

export function ProfilePage() {
  const [name, setName] = useState('Admin User')
  const [headline, setHeadline] = useState('Senior Full Stack & AI Systems Architect')
  const [email, setEmail] = useState('admin@careerpilot.ai')
  const [location, setLocation] = useState('San Francisco, CA (Remote)')
  const [bio, setBio] = useState('Passionate about building scalable AI-driven applications, clean UI interfaces, and high-performance cloud architectures.')
  const [isSaving, setIsSaving] = useState(false)

  const handleSave = () => {
    setIsSaving(true)
    setTimeout(() => {
      setIsSaving(false)
      toast.success('Profile details updated!')
    }, 1000)
  }

  return (
    <div className="space-y-8 pb-12 max-w-5xl mx-auto">
      {/* Banner & Avatar Card */}
      <GlassCard padding="none" glowColor="blue" className="overflow-hidden">
        <div className="h-36 bg-gradient-to-r from-ai-blue via-purple-600 to-sky-blue relative">
          <div className="absolute inset-0 bg-black/20" />
        </div>
        <div className="px-8 pb-6 flex flex-col sm:flex-row sm:items-end justify-between gap-4 relative z-10 -mt-12">
          <div className="flex items-end gap-5">
            <div className="w-24 h-24 rounded-2xl bg-gradient-to-br from-ai-blue to-purple-700 border-4 border-[#121215] flex items-center justify-center text-white text-3xl font-extrabold shadow-2xl shrink-0">
              AU
            </div>
            <div className="pb-1">
              <h1 className="text-2xl font-bold text-white tracking-tight">{name}</h1>
              <p className="text-xs text-ai-blue font-semibold">{headline}</p>
              <p className="text-[11px] text-white/50">{location}</p>
            </div>
          </div>

          <div className="btn-flex-group pb-1">
            <GlassButton variant="primary" size="md" isLoading={isSaving} onClick={handleSave}>
              Save Profile Changes
            </GlassButton>
          </div>
        </div>
      </GlassCard>

      {/* Grid Details */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="space-y-6">
          <GlassCard padding="md" className="space-y-3">
            <h3 className="text-xs font-bold text-white uppercase tracking-wider border-b border-white/[0.08] pb-2">
              Account Overview
            </h3>
            <div className="space-y-2 text-xs">
              <div>
                <span className="text-white/40 font-semibold block">Email Address</span>
                <span className="text-white font-medium">{email}</span>
              </div>
              <div>
                <span className="text-white/40 font-semibold block">Plan Membership</span>
                <span className="text-emerald-400 font-bold">Enterprise Pro ($49/mo)</span>
              </div>
              <div>
                <span className="text-white/40 font-semibold block">Verification Status</span>
                <span className="text-ai-blue font-semibold">✓ Verified Developer</span>
              </div>
            </div>
          </GlassCard>
        </div>

        <div className="lg:col-span-2 space-y-6">
          <GlassCard padding="md" className="space-y-4">
            <h3 className="text-sm font-bold text-white uppercase tracking-wider border-b border-white/[0.08] pb-3">
              Edit Public Bio & Skills
            </h3>

            <div className="space-y-3">
              <div>
                <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Full Name</label>
                <input
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
                />
              </div>

              <div>
                <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Professional Headline</label>
                <input
                  type="text"
                  value={headline}
                  onChange={(e) => setHeadline(e.target.value)}
                  className="w-full px-3 py-2 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue"
                />
              </div>

              <div>
                <label className="block text-[11px] font-bold text-white/50 uppercase mb-1">Bio</label>
                <textarea
                  value={bio}
                  onChange={(e) => setBio(e.target.value)}
                  rows={4}
                  className="w-full p-3 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white focus:outline-none focus:border-ai-blue resize-none"
                />
              </div>
            </div>
          </GlassCard>
        </div>
      </div>
    </div>
  )
}
