import { useState } from 'react'
import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/glass-card'
import { GlassButton } from '@/components/ui/glass-button'
import { cn } from '@/lib/utils'
import toast from 'react-hot-toast'

interface DocumentItem {
  id: string
  name: string
  category: 'resume' | 'cover_letter' | 'report' | 'certificate'
  date: string
  size: string
}

const initialDocs: DocumentItem[] = [
  { id: '1', name: 'Senior_FullStack_Resume_v2.pdf', category: 'resume', date: '2 hours ago', size: '2.4 MB' },
  { id: '2', name: 'Cover_Letter_NexusAI.docx', category: 'cover_letter', date: 'Yesterday', size: '1.1 MB' },
  { id: '3', name: 'ATS_Diagnostic_Report_88.pdf', category: 'report', date: '3 days ago', size: '0.9 MB' },
  { id: '4', name: 'AWS_Certified_Architect.pdf', category: 'certificate', date: '1 week ago', size: '1.8 MB' },
  { id: '5', name: 'Frontend_Engineer_Resume_v1.pdf', category: 'resume', date: '2 weeks ago', size: '2.1 MB' },
]

export function DocumentsPage() {
  const [docs, setDocs] = useState<DocumentItem[]>(initialDocs)
  const [activeCategory, setActiveCategory] = useState<string>('all')
  const [searchQuery, setSearchQuery] = useState('')
  const [previewDoc, setPreviewDoc] = useState<DocumentItem | null>(null)

  const handleDelete = (id: string) => {
    setDocs(docs.filter(d => d.id !== id))
    toast.success('Document deleted')
  }

  const handleUpload = () => {
    const newDoc: DocumentItem = {
      id: `doc-${Date.now()}`,
      name: `Uploaded_Resume_${Date.now().toString().slice(-4)}.pdf`,
      category: 'resume',
      date: 'Just now',
      size: '1.9 MB',
    }
    setDocs([newDoc, ...docs])
    toast.success('File uploaded successfully!')
  }

  const filteredDocs = docs.filter((d) => {
    const matchesCat = activeCategory === 'all' || d.category === activeCategory
    const matchesQuery = d.name.toLowerCase().includes(searchQuery.toLowerCase())
    return matchesCat && matchesQuery
  })

  return (
    <div className="space-y-8 pb-12">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white tracking-tight flex items-center gap-2">
            Document Center <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-ai-blue/20 text-ai-blue border border-ai-blue/30">{docs.length} Files</span>
          </h1>
          <p className="text-sm text-white/60 mt-1">Store, organize, preview, and manage all your career documents</p>
        </div>

        <div className="btn-flex-group">
          <GlassButton
            variant="primary"
            size="md"
            icon={<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" x2="12" y1="3" y2="15"/></svg>}
            onClick={handleUpload}
          >
            Upload File
          </GlassButton>
        </div>
      </div>

      {/* Filter & Search Bar */}
      <GlassCard padding="sm" className="flex flex-col sm:flex-row items-center justify-between gap-4">
        <div className="flex flex-wrap items-center gap-2">
          {['all', 'resume', 'cover_letter', 'report', 'certificate'].map((cat) => (
            <button
              key={cat}
              onClick={() => setActiveCategory(cat)}
              className={cn(
                'px-3 py-1.5 rounded-xl text-xs font-bold uppercase tracking-wider border transition-all cursor-pointer capitalize',
                activeCategory === cat
                  ? 'bg-ai-blue text-white border-ai-blue shadow-md shadow-ai-blue/30'
                  : 'bg-white/[0.04] text-white/60 border-white/10 hover:bg-white/[0.08]'
              )}
            >
              {cat.replace('_', ' ')}
            </button>
          ))}
        </div>

        <input
          type="text"
          placeholder="Filter documents by name..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="w-full sm:w-64 px-3 py-1.5 text-xs bg-white/[0.04] border border-white/10 rounded-xl text-white placeholder-white/40 focus:outline-none focus:border-ai-blue"
        />
      </GlassCard>

      {/* Document Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {filteredDocs.map((doc) => (
          <GlassCard key={doc.id} padding="md" hoverEffect glowColor="blue" className="flex flex-col justify-between space-y-4">
            <div className="flex items-start justify-between gap-3">
              <div className="w-10 h-10 rounded-xl bg-ai-blue/15 text-ai-blue flex items-center justify-center border border-ai-blue/30 shrink-0">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/></svg>
              </div>
              <span className="text-[10px] font-bold uppercase px-2 py-0.5 rounded bg-white/[0.06] text-white/70 border border-white/10">
                {doc.category.replace('_', ' ')}
              </span>
            </div>

            <div>
              <h4 className="text-xs font-bold text-white truncate cursor-pointer hover:text-ai-blue transition-colors" onClick={() => setPreviewDoc(doc)}>
                {doc.name}
              </h4>
              <p className="text-[11px] text-white/40 mt-1">{doc.date} • {doc.size}</p>
            </div>

            <div className="flex items-center justify-between border-t border-white/[0.06] pt-3">
              <button
                onClick={() => setPreviewDoc(doc)}
                className="text-xs font-semibold text-ai-blue hover:underline cursor-pointer"
              >
                Preview File
              </button>
              <button
                onClick={() => handleDelete(doc.id)}
                className="text-xs font-semibold text-rose-400 hover:underline cursor-pointer"
              >
                Delete
              </button>
            </div>
          </GlassCard>
        ))}
      </div>

      {/* Preview Modal Overlay */}
      {previewDoc && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-md">
          <GlassCard padding="lg" glowColor="blue" className="max-w-md w-full space-y-4">
            <div className="flex items-center justify-between border-b border-white/[0.08] pb-3">
              <h3 className="text-sm font-bold text-white truncate">{previewDoc.name}</h3>
              <button onClick={() => setPreviewDoc(null)} className="text-white/40 hover:text-white text-lg cursor-pointer">×</button>
            </div>
            <div className="p-8 rounded-xl bg-white/[0.02] border border-white/[0.06] text-center space-y-3">
              <div className="w-12 h-12 rounded-xl bg-ai-blue/20 text-ai-blue flex items-center justify-center mx-auto border border-ai-blue/30">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/></svg>
              </div>
              <p className="text-xs text-white/80">Document ready for viewing / download</p>
              <p className="text-[11px] text-white/40">{previewDoc.size} • Last modified {previewDoc.date}</p>
            </div>
            <div className="flex justify-end gap-2 pt-2">
              <GlassButton variant="secondary" size="sm" onClick={() => setPreviewDoc(null)}>Close</GlassButton>
              <GlassButton variant="primary" size="sm" onClick={() => { toast.success(`Downloading ${previewDoc.name}...`); setPreviewDoc(null); }}>Download File</GlassButton>
            </div>
          </GlassCard>
        </div>
      )}
    </div>
  )
}
