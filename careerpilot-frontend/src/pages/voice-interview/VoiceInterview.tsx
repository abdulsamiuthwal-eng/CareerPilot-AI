import { useState, useRef } from 'react'
import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/glass-card'
import { GlassButton } from '@/components/ui/glass-button'
import { cn } from '@/lib/utils'
import toast from 'react-hot-toast'

export function VoiceInterviewPage() {
  const [isRecording, setIsRecording] = useState(false)
  const [transcription, setTranscription] = useState('')
  const [isProcessing, setIsProcessing] = useState(false)
  const [audioScore, setAudioScore] = useState<number | null>(null)

  const handleToggleRecord = () => {
    if (isRecording) {
      setIsRecording(false)
      setIsProcessing(true)
      setTimeout(() => {
        setIsProcessing(false)
        setTranscription(
          'In my previous role as Senior Architect, I implemented a microservices architecture using FastAPI, Python, and React, which reduced systemic API latency by 35% and improved deployment reliability.'
        )
        setAudioScore(91)
        toast.success('Voice recording transcribed & analyzed!')
      }, 1500)
    } else {
      setIsRecording(true)
      setTranscription('')
      setAudioScore(null)
      toast.success('Microphone active. Start speaking...')
    }
  }

  return (
    <div className="space-y-8 pb-12">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white tracking-tight flex items-center gap-2">
            AI Voice Interview Assistant <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-ai-blue/20 text-ai-blue border border-ai-blue/30">Speech-to-Text AI</span>
          </h1>
          <p className="text-sm text-white/60 mt-1">Real-time voice response recording, speech-to-text transcript, and vocal clarity scoring</p>
        </div>
      </div>

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Mic Control & Audio Visualizer (5 Cols) */}
        <div className="lg:col-span-5 space-y-6">
          <GlassCard padding="lg" glowColor="blue" className="text-center space-y-6">
            <h3 className="text-sm font-bold text-white uppercase tracking-wider">Voice Recording Console</h3>

            {/* Visualizer Circle */}
            <div className="relative w-40 h-40 mx-auto flex items-center justify-center">
              {isRecording && (
                <>
                  <div className="absolute inset-0 rounded-full bg-ai-blue/20 animate-ping" />
                  <div className="absolute inset-2 rounded-full bg-ai-blue/30 animate-pulse" />
                </>
              )}
              <button
                onClick={handleToggleRecord}
                className={cn(
                  'relative z-10 w-28 h-28 rounded-full flex flex-col items-center justify-center transition-all duration-300 shadow-2xl cursor-pointer border-2',
                  isRecording
                    ? 'bg-rose-500 text-white border-rose-400 shadow-rose-500/50 scale-105'
                    : 'bg-gradient-to-br from-ai-blue to-purple-600 text-white border-white/20 hover:scale-105 shadow-ai-blue/40'
                )}
              >
                <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                  <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3z"/>
                  <path d="M19 10v2a7 7 0 0 1-14 0v-2"/>
                  <line x1="12" x2="12" y1="19" y2="22"/>
                </svg>
                <span className="text-[10px] font-bold uppercase mt-1">
                  {isRecording ? 'Stop Mic' : 'Start Mic'}
                </span>
              </button>
            </div>

            <p className="text-xs text-white/60">
              {isRecording ? 'Listening... Speak clearly into your microphone.' : 'Click mic button to start voice recording.'}
            </p>

            <div className="pt-2">
              <GlassButton
                variant={isRecording ? 'danger' : 'primary'}
                size="md"
                className="w-full"
                isLoading={isProcessing}
                onClick={handleToggleRecord}
              >
                {isRecording ? 'Finish Recording' : 'Start Voice Test'}
              </GlassButton>
            </div>
          </GlassCard>
        </div>

        {/* Live Transcript & Vocal Metrics (7 Cols) */}
        <div className="lg:col-span-7 space-y-6">
          <GlassCard padding="lg" className="space-y-4 min-h-[380px]">
            <div className="flex items-center justify-between border-b border-white/[0.08] pb-3">
              <h3 className="text-xs font-bold text-white uppercase tracking-wider">Speech-to-Text Transcript</h3>
              {audioScore && (
                <span className="px-2.5 py-0.5 rounded-full text-xs font-extrabold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
                  Vocal Clarity: {audioScore}%
                </span>
              )}
            </div>

            <div className="p-4 rounded-xl bg-white/[0.03] border border-white/[0.06] min-h-[180px]">
              {transcription ? (
                <p className="text-xs text-white/90 leading-relaxed font-mono">{transcription}</p>
              ) : (
                <p className="text-xs text-white/30 italic">No audio recorded yet. Click the microphone to capture voice responses.</p>
              )}
            </div>

            {audioScore && (
              <div className="grid grid-cols-3 gap-3 pt-2">
                <div className="p-3 rounded-xl bg-white/[0.02] border border-white/[0.06] text-center">
                  <p className="text-[10px] text-white/40 font-bold uppercase">Pace / Speed</p>
                  <p className="text-xs font-bold text-emerald-400 mt-1">135 WPM (Optimal)</p>
                </div>
                <div className="p-3 rounded-xl bg-white/[0.02] border border-white/[0.06] text-center">
                  <p className="text-[10px] text-white/40 font-bold uppercase">Tone Confidence</p>
                  <p className="text-xs font-bold text-ai-blue mt-1">94% High</p>
                </div>
                <div className="p-3 rounded-xl bg-white/[0.02] border border-white/[0.06] text-center">
                  <p className="text-[10px] text-white/40 font-bold uppercase">Filler Words</p>
                  <p className="text-xs font-bold text-purple-400 mt-1">1 (Minimal)</p>
                </div>
              </div>
            )}
          </GlassCard>
        </div>
      </div>
    </div>
  )
}
