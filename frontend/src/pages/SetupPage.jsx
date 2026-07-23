import { useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { useDropzone } from 'react-dropzone'
import { toast } from 'react-hot-toast'
import { Upload, FileText, ChevronRight, Loader2, X } from 'lucide-react'
import { createSession } from '../services/api'
import { useInterviewStore } from '../store/interviewStore'
import clsx from 'clsx'

const ROLES = [
  { value: 'AI/ML Engineer', label: 'AI/ML Engineer', desc: 'Machine learning, deep learning, NLP' },
  { value: 'Data Scientist', label: 'Data Scientist', desc: 'Statistics, analysis, modeling' },
]

const LEVELS = [
  { value: 'intern', label: 'Intern', desc: 'Foundational concepts, basic applications' },
  { value: 'junior', label: 'Junior', desc: 'Practical knowledge, 1-2 years experience' },
  { value: 'senior', label: 'Senior', desc: 'Architecture, tradeoffs, deep expertise' },
]

export default function SetupPage() {
  const navigate = useNavigate()
  const setSession = useInterviewStore((s) => s.setSession)

  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [role, setRole] = useState('')
  const [level, setLevel] = useState('')
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)

  const onDrop = useCallback((accepted) => {
    if (accepted.length > 0) setFile(accepted[0])
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'] },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024,
  })

  const handleSubmit = async () => {
    if (!name.trim()) return toast.error('Please enter your name')
    if (!role) return toast.error('Please select a role')
    if (!level) return toast.error('Please select experience level')
    if (!file) return toast.error('Please upload your resume')

    setLoading(true)
    try {
      const formData = new FormData()
      formData.append('candidate_name', name.trim())
      if (email) formData.append('candidate_email', email.trim())
      formData.append('target_role', role)
      formData.append('experience_level', level)
      formData.append('resume', file)

      const { data } = await createSession(formData)
      setSession(data.session_id, data.candidate_name, data.target_role)
      toast.success('Session created! Starting interview...')
      navigate(`/interview/${data.session_id}`)
    } catch (err) {
      toast.error(err.message)
    } finally {
      setLoading(false)
    }
  }

  const isReady = name && role && level && file

  return (
    <div className="min-h-screen bg-slate-50 flex items-start justify-center px-4 py-12">
      <div className="w-full max-w-lg">
        <div className="mb-8">
          <h1 className="text-2xl font-bold text-slate-900">Set up your interview</h1>
          <p className="text-slate-500 mt-1">Upload your resume, choose your role and experience level.</p>
        </div>

        <div className="space-y-5">
          {/* Name */}
          <div className="card">
            <label className="block text-sm font-medium text-slate-700 mb-1.5">Your Name *</label>
            <input
              className="input"
              placeholder="Divyansh Maurya"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
          </div>

          {/* Email */}
          <div className="card">
            <label className="block text-sm font-medium text-slate-700 mb-1.5">Email (optional)</label>
            <input
              className="input"
              type="email"
              placeholder="you@example.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>

          {/* Role Selection */}
          <div className="card">
            <label className="block text-sm font-medium text-slate-700 mb-3">Target Role *</label>
            <div className="grid grid-cols-1 gap-2">
              {ROLES.map((r) => (
                <button
                  key={r.value}
                  onClick={() => setRole(r.value)}
                  className={clsx(
                    'w-full text-left px-4 py-3 rounded-lg border transition-all',
                    role === r.value
                      ? 'border-brand-500 bg-brand-50 text-brand-700'
                      : 'border-slate-200 hover:border-slate-300 text-slate-700'
                  )}
                >
                  <div className="font-medium text-sm">{r.label}</div>
                  <div className="text-xs text-slate-400 mt-0.5">{r.desc}</div>
                </button>
              ))}
            </div>
          </div>

          {/* Experience Level */}
          <div className="card">
            <label className="block text-sm font-medium text-slate-700 mb-3">Experience Level *</label>
            <div className="grid grid-cols-3 gap-2">
              {LEVELS.map((l) => (
                <button
                  key={l.value}
                  onClick={() => setLevel(l.value)}
                  className={clsx(
                    'text-left px-3 py-3 rounded-lg border transition-all',
                    level === l.value
                      ? 'border-brand-500 bg-brand-50 text-brand-700'
                      : 'border-slate-200 hover:border-slate-300 text-slate-700'
                  )}
                >
                  <div className="font-medium text-sm">{l.label}</div>
                  <div className="text-xs text-slate-400 mt-0.5 leading-tight">{l.desc}</div>
                </button>
              ))}
            </div>
          </div>

          {/* Resume Upload */}
          <div className="card">
            <label className="block text-sm font-medium text-slate-700 mb-3">Resume (PDF) *</label>
            {file ? (
              <div className="flex items-center gap-3 p-3 bg-slate-50 rounded-lg border border-slate-200">
                <FileText className="w-5 h-5 text-brand-600 shrink-0" />
                <span className="text-sm text-slate-700 flex-1 truncate">{file.name}</span>
                <button onClick={() => setFile(null)} className="text-slate-400 hover:text-slate-600">
                  <X className="w-4 h-4" />
                </button>
              </div>
            ) : (
              <div
                {...getRootProps()}
                className={clsx(
                  'border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors',
                  isDragActive
                    ? 'border-brand-500 bg-brand-50'
                    : 'border-slate-300 hover:border-slate-400'
                )}
              >
                <input {...getInputProps()} />
                <Upload className="w-8 h-8 text-slate-400 mx-auto mb-2" />
                <p className="text-sm text-slate-600">
                  {isDragActive ? 'Drop your resume here' : 'Drag & drop or click to upload'}
                </p>
                <p className="text-xs text-slate-400 mt-1">PDF only, max 10MB</p>
              </div>
            )}
          </div>

          {/* Submit */}
          <button
            onClick={handleSubmit}
            disabled={!isReady || loading}
            className="btn-primary w-full flex items-center justify-center gap-2"
          >
            {loading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                Processing resume...
              </>
            ) : (
              <>
                Start Interview
                <ChevronRight className="w-4 h-4" />
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  )
}