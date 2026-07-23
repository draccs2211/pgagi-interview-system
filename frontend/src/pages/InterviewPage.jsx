import { useEffect, useState, useRef } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { toast } from 'react-hot-toast'
import { Send, Loader2, Brain, CheckCircle2, Tag, Mic, MicOff } from 'lucide-react'
import { getNextQuestion, submitAnswer } from '../services/api'
import { useSpeechRecognition } from '../hooks/useSpeechRecognition'
import clsx from 'clsx'

const TOTAL = 5

const TYPE_COLOR = {
  conceptual: 'bg-blue-50 text-blue-700',
  applied: 'bg-green-50 text-green-700',
  'problem-solving': 'bg-orange-50 text-orange-700',
  'system-design': 'bg-purple-50 text-purple-700',
  tradeoffs: 'bg-rose-50 text-rose-700',
}

export default function InterviewPage() {
  const { sessionId } = useParams()
  const navigate = useNavigate()

  const [messages, setMessages] = useState([])
  const [currentQuestion, setCurrentQuestion] = useState(null)
  const [answer, setAnswer] = useState('')
  const [loading, setLoading] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [progress, setProgress] = useState(0)
  const [done, setDone] = useState(false)

  const bottomRef = useRef(null)

  const { listening, start, stop } = useSpeechRecognition({
    onResult: (transcript) => setAnswer(transcript),
  })

  // IS TARAH:
  const hasLoaded = useRef(false)

  useEffect(() => {
    if (hasLoaded.current) return
    hasLoaded.current = true
    loadNextQuestion()
  }, [])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const loadNextQuestion = async () => {
    setLoading(true)
    try {
      const { data } = await getNextQuestion(sessionId)
      setCurrentQuestion(data)
      setMessages((prev) => [...prev, { type: 'question', ...data }])
    } catch (err) {
      toast.error('Failed to load question: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async () => {
    if (!answer.trim() || !currentQuestion) return
    if (listening) stop()

    const answerText = answer.trim()
    setAnswer('')
    setSubmitting(true)

    setMessages((prev) => [...prev, { type: 'answer', text: answerText }])

    try {
      const { data } = await submitAnswer({
        session_id: sessionId,
        question_id: currentQuestion.question_id,
        answer_text: answerText,
      })

      const newProgress = progress + 1
      setProgress(newProgress)
      setCurrentQuestion(null)

      if (data.interview_complete) {
        setDone(true)
        setMessages((prev) => [
          ...prev,
          { type: 'system', text: 'Interview complete! Generating your report...' },
        ])
      } else {
        await loadNextQuestion()
      }
    } catch (err) {
      toast.error(err.message)
      setMessages((prev) => prev.slice(0, -1))
      setAnswer(answerText)
    } finally {
      setSubmitting(false)
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) handleSubmit()
  }

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 px-6 py-4">
        <div className="max-w-3xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-brand-600 rounded-lg flex items-center justify-center">
              <Brain className="w-4 h-4 text-white" />
            </div>
            <div>
              <div className="font-semibold text-slate-900 text-sm">AI Technical Interview</div>
              <div className="text-xs text-slate-400">Session {sessionId.slice(0, 8)}...</div>
            </div>
          </div>

          {/* Progress */}
          <div className="flex items-center gap-3">
            <span className="text-sm text-slate-500">{progress}/{TOTAL}</span>
            <div className="flex gap-1">
              {Array.from({ length: TOTAL }).map((_, i) => (
                <div
                  key={i}
                  className={clsx(
                    'w-6 h-1.5 rounded-full transition-colors',
                    i < progress ? 'bg-brand-600' : 'bg-slate-200'
                  )}
                />
              ))}
            </div>
          </div>
        </div>
      </header>

      {/* Messages */}
      <main className="flex-1 overflow-y-auto px-4 py-6">
        <div className="max-w-3xl mx-auto space-y-4">
          {messages.map((msg, i) => {
            if (msg.type === 'question') {
              return (
                <div key={i} className="flex gap-3">
                  <div className="w-8 h-8 bg-brand-100 rounded-full flex items-center justify-center shrink-0 mt-0.5">
                    <Brain className="w-4 h-4 text-brand-600" />
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1.5">
                      <span className="text-xs font-medium text-slate-500">
                        Question {msg.order_index + 1}
                      </span>
                      {msg.question_type && (
                        <span className={clsx(
                          'text-xs font-medium px-2 py-0.5 rounded-full',
                          TYPE_COLOR[msg.question_type] || 'bg-slate-100 text-slate-600'
                        )}>
                          {msg.question_type}
                        </span>
                      )}
                    </div>
                    <div className="bg-white rounded-xl rounded-tl-sm border border-slate-200 px-4 py-3 shadow-sm">
                      <p className="text-slate-800 leading-relaxed">{msg.question_text}</p>
                      {msg.source_topics?.length > 0 && (
                        <div className="flex items-center gap-1.5 mt-2 pt-2 border-t border-slate-100">
                          <Tag className="w-3 h-3 text-slate-400" />
                          <span className="text-xs text-slate-400">
                            {msg.source_topics.join(', ')}
                          </span>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              )
            }

            if (msg.type === 'answer') {
              return (
                <div key={i} className="flex gap-3 flex-row-reverse">
                  <div className="w-8 h-8 bg-slate-200 rounded-full flex items-center justify-center shrink-0 mt-0.5 text-xs font-semibold text-slate-600">
                    You
                  </div>
                  <div className="flex-1 flex justify-end">
                    <div className="bg-brand-600 text-white rounded-xl rounded-tr-sm px-4 py-3 max-w-lg">
                      <p className="leading-relaxed">{msg.text}</p>
                    </div>
                  </div>
                </div>
              )
            }

            if (msg.type === 'system') {
              return (
                <div key={i} className="flex justify-center">
                  <div className="flex items-center gap-2 bg-green-50 text-green-700 text-sm px-4 py-2 rounded-full">
                    <CheckCircle2 className="w-4 h-4" />
                    {msg.text}
                  </div>
                </div>
              )
            }
            return null
          })}

          {loading && (
            <div className="flex gap-3">
              <div className="w-8 h-8 bg-brand-100 rounded-full flex items-center justify-center shrink-0">
                <Loader2 className="w-4 h-4 text-brand-600 animate-spin" />
              </div>
              <div className="bg-white rounded-xl rounded-tl-sm border border-slate-200 px-4 py-3">
                <div className="flex gap-1">
                  <div className="w-2 h-2 bg-slate-300 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                  <div className="w-2 h-2 bg-slate-300 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                  <div className="w-2 h-2 bg-slate-300 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
              </div>
            </div>
          )}

          <div ref={bottomRef} />
        </div>
      </main>

      {/* Input Area */}
      <footer className="bg-white border-t border-slate-200 px-4 py-4">
        <div className="max-w-3xl mx-auto">
          {done ? (
            <button
              onClick={() => navigate(`/report/${sessionId}`)}
              className="btn-primary w-full flex items-center justify-center gap-2"
            >
              <CheckCircle2 className="w-4 h-4" />
              View My Report
            </button>
          ) : (
            <>
              {/* ASR status indicator */}
              {listening && (
                <div className="flex items-center gap-2 text-red-500 text-sm mb-2">
                  <div className="w-2 h-2 bg-red-500 rounded-full animate-pulse" />
                  Listening... speak your answer
                </div>
              )}

              <div className="flex gap-3 items-end">
                <textarea
                  rows={3}
                  placeholder={listening ? 'Listening...' : 'Type your answer or use mic... (Ctrl+Enter to submit)'}
                  className="input flex-1 resize-none"
                  value={answer}
                  onChange={(e) => setAnswer(e.target.value)}
                  onKeyDown={handleKeyDown}
                  disabled={submitting || loading || done}
                />

                {/* Mic button */}
                <button
                  onClick={listening ? stop : start}
                  disabled={submitting || loading || done}
                  title={listening ? 'Stop recording' : 'Start voice input'}
                  className={clsx(
                    'h-[76px] w-12 rounded-lg border transition-all flex items-center justify-center',
                    listening
                      ? 'bg-red-500 border-red-500 text-white animate-pulse'
                      : 'bg-white border-slate-300 text-slate-600 hover:border-brand-400 hover:text-brand-600'
                  )}
                >
                  {listening ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
                </button>

                {/* Send button */}
                <button
                  onClick={handleSubmit}
                  disabled={!answer.trim() || submitting || loading || done}
                  className="btn-primary h-[76px] px-5 flex items-center justify-center"
                >
                  {submitting
                    ? <Loader2 className="w-5 h-5 animate-spin" />
                    : <Send className="w-5 h-5" />
                  }
                </button>
              </div>

              <p className="text-xs text-slate-400 mt-2 text-center">
                Ctrl+Enter to submit • 🎤 mic button for voice input (Chrome only)
              </p>
            </>
          )}
        </div>
      </footer>
    </div>
  )
}