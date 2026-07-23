import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { toast } from 'react-hot-toast'
import {
  CheckCircle2, TrendingUp, AlertCircle, BookOpen,
  Clock, RefreshCw, Loader2, ChevronDown, ChevronUp, Brain
} from 'lucide-react'
import { generateReport } from '../services/api'
import clsx from 'clsx'

const LEVEL_BADGE = {
  intern: 'bg-blue-50 text-blue-700',
  junior: 'bg-amber-50 text-amber-700',
  senior: 'bg-purple-50 text-purple-700',
}

export default function ReportPage() {
  const { sessionId } = useParams()
  const navigate = useNavigate()
  const [report, setReport] = useState(null)
  const [loading, setLoading] = useState(true)
  const [expandedQA, setExpandedQA] = useState({})

  useEffect(() => {
    fetchReport()
  }, [])

  const fetchReport = async () => {
    setLoading(true)
    try {
      const { data } = await generateReport(sessionId)
      setReport(data)
    } catch (err) {
      toast.error(err.message)
    } finally {
      setLoading(false)
    }
  }

  const toggleQA = (i) =>
    setExpandedQA((prev) => ({ ...prev, [i]: !prev[i] }))

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <div className="text-center">
          <Loader2 className="w-10 h-10 text-brand-600 animate-spin mx-auto mb-4" />
          <p className="text-slate-600 font-medium">Generating your report...</p>
          <p className="text-sm text-slate-400 mt-1">Analyzing your responses</p>
        </div>
      </div>
    )
  }

  if (!report) return null

  return (
    <div className="min-h-screen bg-slate-50 px-4 py-10">
      <div className="max-w-3xl mx-auto space-y-6">

        {/* Header */}
        <div className="card">
          <div className="flex items-start justify-between">
            <div>
              <div className="flex items-center gap-2 mb-1">
                <CheckCircle2 className="w-5 h-5 text-green-500" />
                <span className="text-sm font-medium text-green-600">Interview Complete</span>
              </div>
              <h1 className="text-2xl font-bold text-slate-900">{report.candidate_name}</h1>
              <div className="flex items-center gap-2 mt-1">
                <p className="text-slate-500">{report.target_role}</p>
                {report.experience_level && (
                  <span className={clsx(
                    'text-xs font-medium px-2.5 py-0.5 rounded-full capitalize',
                    LEVEL_BADGE[report.experience_level] || 'bg-slate-100 text-slate-600'
                  )}>
                    {report.experience_level}
                  </span>
                )}
              </div>
            </div>
            {report.duration_minutes && (
              <div className="flex items-center gap-1.5 text-sm text-slate-400 bg-slate-50 px-3 py-1.5 rounded-lg">
                <Clock className="w-4 h-4" />
                {report.duration_minutes} min
              </div>
            )}
          </div>
          <p className="text-slate-600 mt-4 leading-relaxed border-t border-slate-100 pt-4">
            {report.summary}
          </p>
        </div>

        {/* Topics Covered */}
        <div className="card">
          <div className="flex items-center gap-2 mb-3">
            <BookOpen className="w-4 h-4 text-brand-600" />
            <h2 className="font-semibold text-slate-900">Topics Covered</h2>
          </div>
          <div className="flex flex-wrap gap-2">
            {report.topics_covered.map((t) => (
              <span key={t} className="bg-brand-50 text-brand-700 text-sm px-3 py-1 rounded-full">
                {t}
              </span>
            ))}
          </div>
        </div>

        {/* Strengths + Areas to Improve */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="card">
            <div className="flex items-center gap-2 mb-3">
              <TrendingUp className="w-4 h-4 text-green-600" />
              <h2 className="font-semibold text-slate-900">Strengths</h2>
            </div>
            {report.strengths.length > 0 ? (
              <ul className="space-y-2">
                {report.strengths.map((s, i) => (
                  <li key={i} className="flex items-start gap-2 text-sm text-slate-600">
                    <CheckCircle2 className="w-4 h-4 text-green-500 mt-0.5 shrink-0" />
                    {s}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-slate-400 italic">No notable strengths identified.</p>
            )}
          </div>

          <div className="card">
            <div className="flex items-center gap-2 mb-3">
              <AlertCircle className="w-4 h-4 text-amber-600" />
              <h2 className="font-semibold text-slate-900">Areas to Improve</h2>
            </div>
            {report.areas_to_improve.length > 0 ? (
              <ul className="space-y-2">
                {report.areas_to_improve.map((a, i) => (
                  <li key={i} className="flex items-start gap-2 text-sm text-slate-600">
                    <AlertCircle className="w-4 h-4 text-amber-500 mt-0.5 shrink-0" />
                    {a}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-slate-400 italic">No specific areas noted.</p>
            )}
          </div>
        </div>

        {/* Overall Assessment */}
        <div className="card border-brand-200 bg-brand-50">
          <div className="flex items-center gap-2 mb-2">
            <Brain className="w-4 h-4 text-brand-600" />
            <h2 className="font-semibold text-brand-900">Overall Assessment</h2>
          </div>
          <p className="text-brand-800 leading-relaxed">{report.overall_assessment}</p>
        </div>

        {/* Q&A Transcript */}
        <div className="card">
          <h2 className="font-semibold text-slate-900 mb-4">Interview Transcript</h2>
          <div className="space-y-3">
            {report.qa_transcript.map((qa, i) => (
              <div key={i} className="border border-slate-200 rounded-lg overflow-hidden">
                <button
                  onClick={() => toggleQA(i)}
                  className="w-full flex items-start justify-between gap-3 p-4 text-left hover:bg-slate-50 transition-colors"
                >
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-xs font-medium text-slate-400">Q{i + 1}</span>
                      <span className="text-xs bg-slate-100 text-slate-600 px-2 py-0.5 rounded-full">
                        {qa.question_type}
                      </span>
                      {qa.source_topics?.length > 0 && (
                        <span className="text-xs text-slate-400">
                          · {qa.source_topics.join(', ')}
                        </span>
                      )}
                    </div>
                    <p className="text-sm font-medium text-slate-800">{qa.question}</p>
                  </div>
                  {expandedQA[i]
                    ? <ChevronUp className="w-4 h-4 text-slate-400 shrink-0 mt-1" />
                    : <ChevronDown className="w-4 h-4 text-slate-400 shrink-0 mt-1" />
                  }
                </button>
                {expandedQA[i] && (
                  <div className="px-4 pb-4 border-t border-slate-100 bg-slate-50">
                    <p className="text-sm text-slate-600 mt-3 leading-relaxed">{qa.answer}</p>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Actions */}
        <div className="flex gap-3 pb-6">
          <button
            onClick={() => navigate('/setup')}
            className="btn-primary flex items-center gap-2"
          >
            <RefreshCw className="w-4 h-4" />
            New Interview
          </button>
          <button onClick={() => navigate('/')} className="btn-secondary">
            Home
          </button>
        </div>

      </div>
    </div>
  )
}