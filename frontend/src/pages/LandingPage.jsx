import { useNavigate } from 'react-router-dom'
import { Brain, FileText, MessageSquare, BarChart3, ChevronRight, Cpu } from 'lucide-react'

const features = [
  {
    icon: FileText,
    title: 'Resume-Aware Questions',
    desc: 'Questions tailored to your actual skills and experience, not generic templates.',
  },
  {
    icon: Brain,
    title: 'RAG-Powered Knowledge',
    desc: 'Retrieves context from ML textbooks to ground every question in solid theory.',
  },
  {
    icon: MessageSquare,
    title: 'Dynamic Interview Flow',
    desc: 'Adapts question difficulty and type as the interview progresses.',
  },
  {
    icon: BarChart3,
    title: 'Structured Report',
    desc: 'Get a detailed breakdown of strengths, gaps, and overall assessment.',
  },
]

export default function LandingPage() {
  const navigate = useNavigate()

  return (
    <div className="min-h-screen flex flex-col">
      {/* Nav */}
      <nav className="border-b border-slate-200 bg-white">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center gap-3">
          <div className="w-8 h-8 bg-brand-600 rounded-lg flex items-center justify-center">
            <Cpu className="w-4 h-4 text-white" />
          </div>
          <span className="font-semibold text-slate-900">PGAGI Interview System</span>
        </div>
      </nav>

      {/* Hero */}
      <main className="flex-1 flex flex-col items-center justify-center px-6 py-20 text-center">
        <div className="inline-flex items-center gap-2 bg-brand-50 text-brand-700 text-sm font-medium px-4 py-1.5 rounded-full mb-6">
          <Brain className="w-4 h-4" />
          AI-Powered Candidate Screening
        </div>

        <h1 className="text-5xl font-bold text-slate-900 mb-4 max-w-2xl leading-tight">
          Technical Interviews,{' '}
          <span className="text-brand-600">Intelligently Generated</span>
        </h1>

        <p className="text-xl text-slate-500 mb-10 max-w-xl">
          Upload your resume, pick a role, and face an interview powered by RAG—questions
          grounded in real ML knowledge, shaped around your background.
        </p>

        <button
          onClick={() => navigate('/setup')}
          className="btn-primary text-base px-8 py-3 flex items-center gap-2"
        >
          Start Interview
          <ChevronRight className="w-5 h-5" />
        </button>

        {/* Features */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mt-20 max-w-5xl w-full text-left">
          {features.map((f) => (
            <div key={f.title} className="card hover:shadow-md transition-shadow">
              <div className="w-10 h-10 bg-brand-50 rounded-lg flex items-center justify-center mb-3">
                <f.icon className="w-5 h-5 text-brand-600" />
              </div>
              <h3 className="font-semibold text-slate-900 mb-1">{f.title}</h3>
              <p className="text-sm text-slate-500 leading-relaxed">{f.desc}</p>
            </div>
          ))}
        </div>
      </main>
    </div>
  )
}
