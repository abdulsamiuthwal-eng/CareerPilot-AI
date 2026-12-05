import { useState, useEffect, useRef } from 'react'
import { motion } from 'framer-motion'
import { Card, CardHeader, CardTitle, CardContent, Button, Badge, Progress } from '@/components/ui'
import { cn } from '@/lib/utils'
import { resumeApi, atsApi } from '@/lib/api'
import toast from 'react-hot-toast'

interface ResumeItem {
  id: string
  name: string
  title: string
  created_at: string
  score?: number
  version?: number
}

export function ResumePage() {
  const [dragOver, setDragOver] = useState(false)
  const [resumes, setResumes] = useState<ResumeItem[]>([])
  const [selectedResume, setSelectedResume] = useState<ResumeItem | null>(null)
  const [loading, setLoading] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [analysis, setAnalysis] = useState<any>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    loadResumes()
  }, [])

  const loadResumes = async () => {
    try {
      const { data } = await resumeApi.getAll()
      const list = data?.resumes || data || []
      setResumes(Array.isArray(list) ? list : [])
    } catch {
      // not critical
    }
  }

  const handleFileUpload = async (file: File) => {
    if (!file) return
    if (file.type !== 'application/pdf' && !file.name.endsWith('.pdf')) {
      toast.error('Only PDF files are supported')
      return
    }
    if (file.size > 10 * 1024 * 1024) {
      toast.error('File size must be under 10MB')
      return
    }

    setUploading(true)
    const formData = new FormData()
    formData.append('file', file)

    try {
      const { data } = await resumeApi.upload(formData)
      toast.success('Resume uploaded successfully!')
      localStorage.setItem('active_resume_id', data.id || data.resume_id)
      await loadResumes()
    } catch (err: any) {
      toast.error(err?.response?.data?.detail || 'Upload failed')
    } finally {
      setUploading(false)
    }
  }

  const handleDrop = async (e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
    const file = e.dataTransfer.files?.[0]
    if (file) await handleFileUpload(file)
  }

  const handleBrowseClick = () => {
    fileInputRef.current?.click()
  }

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) await handleFileUpload(file)
  }

  const handleAnalyze = async (id: string) => {
    setLoading(true)
    try {
      const { data } = await atsApi.analyze(id)
      const reportId = data.report_id
      const reportData = await atsApi.getReportById(reportId)
      setAnalysis(reportData.data)
      toast.success('ATS analysis complete!')
    } catch (err: any) {
      toast.error(err?.response?.data?.detail || 'Analysis failed')
    } finally {
      setLoading(false)
    }
  }

  const formatDate = (dateStr: string) => {
    try {
      const d = new Date(dateStr)
      const now = new Date()
      const diff = now.getTime() - d.getTime()
      const days = Math.floor(diff / (1000 * 60 * 60 * 24))
      if (days === 0) return 'Today'
      if (days === 1) return 'Yesterday'
      if (days < 7) return `${days} days ago`
      return d.toLocaleDateString()
    } catch {
      return dateStr
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="p-6 max-w-7xl mx-auto space-y-6"
    >
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-charcoal tracking-tight">Resume Management</h1>
          <p className="text-text-secondary text-sm mt-1">Upload, manage, and optimize your resumes</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Upload Resume</CardTitle>
              <Badge variant="info">PDF only</Badge>
            </CardHeader>
            <CardContent>
              <motion.div
                onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
                onDragLeave={() => setDragOver(false)}
                onDrop={handleDrop}
                onClick={handleBrowseClick}
                className={cn(
                  'border-2 border-dashed rounded-2xl p-12 text-center transition-all cursor-pointer',
                  dragOver ? 'border-ai-blue bg-ai-blue/5' : 'border-border/50 hover:border-ai-blue/30 hover:bg-ai-blue/5'
                )}
              >
                <motion.div
                  animate={{ y: [0, -5, 0] }}
                  transition={{ duration: 2, repeat: Infinity }}
                  className="w-16 h-16 rounded-2xl bg-ai-blue/10 flex items-center justify-center mx-auto mb-4"
                >
                  <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#4F8EF7" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" x2="12" y1="3" y2="15"/>
                  </svg>
                </motion.div>
                <h3 className="text-lg font-semibold text-charcoal mb-1">Drop your resume here</h3>
                <p className="text-sm text-text-tertiary mb-4">or click to browse files (PDF, max 10MB)</p>
                <input ref={fileInputRef} type="file" accept=".pdf" className="hidden" onChange={handleFileChange} />
                <Button variant="secondary" size="sm" type="button" disabled={uploading}>
                  {uploading ? 'Uploading...' : 'Browse Files'}
                </Button>
              </motion.div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Your Resumes</CardTitle>
              <Badge variant="info">{resumes.length} total</Badge>
            </CardHeader>
            <CardContent>
              {resumes.length === 0 ? (
                <p className="text-sm text-text-tertiary text-center py-8">No resumes yet. Upload your first resume above.</p>
              ) : (
                <div className="space-y-3">
                  {resumes.map((resume, i) => (
                    <motion.div
                      key={resume.id}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: i * 0.1 }}
                      className={cn(
                        'flex items-center justify-between p-4 rounded-xl border transition-all cursor-pointer',
                        selectedResume?.id === resume.id
                          ? 'bg-ai-blue/5 border-ai-blue/30'
                          : 'bg-surface-secondary/50 border-border/30 hover:bg-surface-secondary'
                      )}
                      onClick={() => {
                        setSelectedResume(resume)
                        localStorage.setItem('active_resume_id', resume.id)
                      }}
                    >
                      <div className="flex items-center gap-4">
                        <div className="w-10 h-10 rounded-xl bg-ai-blue/10 flex items-center justify-center">
                          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#4F8EF7" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                            <path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/>
                          </svg>
                        </div>
                        <div>
                          <p className="text-sm font-medium text-charcoal">{resume.title || resume.name}</p>
                          <p className="text-xs text-text-tertiary">Uploaded {formatDate(resume.created_at)}</p>
                        </div>
                      </div>
                      <div className="flex items-center gap-4">
                        <div className="text-right">
                          <p className={cn(
                            'text-sm font-semibold',
                            (resume.score || 0) >= 80 ? 'text-emerald' : (resume.score || 0) >= 60 ? 'text-amber' : 'text-text-tertiary'
                          )}>
                            {resume.score ?? '-'}%
                          </p>
                          <p className="text-[10px] text-text-tertiary">ATS Score</p>
                        </div>
                        <div className="flex gap-1.5">
                          <button
                            onClick={(e) => { e.stopPropagation(); handleAnalyze(resume.id) }}
                            disabled={loading}
                            className="w-8 h-8 rounded-lg hover:bg-surface-tertiary/50 flex items-center justify-center text-text-tertiary hover:text-charcoal transition-all"
                            title="Analyze"
                          >
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                              <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>
                            </svg>
                          </button>
                        </div>
                      </div>
                    </motion.div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Resume Score</CardTitle>
            </CardHeader>
            <CardContent className="text-center">
              <div className="relative w-36 h-36 mx-auto mb-4">
                <svg className="w-full h-full" viewBox="0 0 120 120">
                  <circle cx="60" cy="60" r="54" fill="none" stroke="#E8E6E1" strokeWidth="8" />
                  <motion.circle
                    cx="60" cy="60" r="54" fill="none" stroke="#4F8EF7" strokeWidth="8"
                    strokeLinecap="round"
                    strokeDasharray={`${2 * Math.PI * 54}`}
                    initial={{ strokeDashoffset: 2 * Math.PI * 54 }}
                    animate={{ strokeDashoffset: 2 * Math.PI * 54 * (1 - (selectedResume?.score || 0) / 100) }}
                    transition={{ duration: 1.5, ease: 'easeOut' }}
                    transform="rotate(-90 60 60)"
                  />
                </svg>
                <div className="absolute inset-0 flex items-center justify-center">
                  <div>
                    <span className="text-3xl font-bold text-charcoal">{selectedResume?.score ?? '--'}</span>
                    <span className="text-sm text-text-tertiary">/100</span>
                  </div>
                </div>
              </div>
              {selectedResume?.score && (
                <Badge variant={selectedResume.score >= 80 ? 'success' : selectedResume.score >= 60 ? 'warning' : 'danger'}>
                  {selectedResume.score >= 80 ? 'Excellent' : selectedResume.score >= 60 ? 'Good' : 'Needs Work'}
                </Badge>
              )}
              <div className="mt-4 space-y-2 text-left">
                {[
                  { label: 'Keywords', score: 0 },
                  { label: 'Formatting', score: 0 },
                  { label: 'Grammar', score: 0 },
                  { label: 'Readability', score: 0 },
                  { label: 'Industry Match', score: 0 },
                ].map((item) => (
                  <div key={item.label}>
                    <div className="flex justify-between text-xs mb-0.5">
                      <span className="text-text-tertiary">{item.label}</span>
                      <span className="text-charcoal font-medium">{item.score}%</span>
                    </div>
                    <Progress value={item.score} size="sm" variant="default" />
                  </div>
                ))}
              </div>
              {!selectedResume && (
                <p className="text-xs text-text-tertiary mt-4">Select a resume to see detailed scores</p>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Quick Actions</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <Button
                variant="secondary"
                className="w-full"
                disabled={!selectedResume || loading}
                onClick={() => selectedResume && handleAnalyze(selectedResume.id)}
              >
                {loading ? 'Analyzing...' : 'Run ATS Analysis'}
              </Button>
              <Button className="w-full" onClick={() => window.location.href = '/ats'}>
                Go to ATS Analysis
              </Button>
              <Button className="w-full" variant="secondary" onClick={handleBrowseClick}>
                Upload New Resume
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </motion.div>
  )
}
