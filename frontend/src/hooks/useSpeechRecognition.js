import { useState, useRef, useCallback } from 'react'

export function useSpeechRecognition({ onResult }) {
  const [listening, setListening] = useState(false)
  const recognitionRef = useRef(null)
  const shouldRestartRef = useRef(false)

  const start = useCallback(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SpeechRecognition) {
      alert('Speech recognition not supported. Please use Chrome.')
      return
    }

    shouldRestartRef.current = true

    const createRecognition = () => {
      const recognition = new SpeechRecognition()
      recognition.lang = 'en-IN'
      recognition.continuous = true
      recognition.interimResults = true

      recognition.onresult = (event) => {
        const transcript = Array.from(event.results)
          .map(r => r[0].transcript)
          .join('')
        onResult(transcript)
      }

      recognition.onend = () => {
        // Auto-restart if user hasn't manually stopped
        if (shouldRestartRef.current) {
          try {
            recognition.start()
          } catch {
            recognitionRef.current = createRecognition()
          }
        } else {
          setListening(false)
        }
      }

      recognition.onerror = (e) => {
        if (e.error === 'no-speech') return // ignore silence
        setListening(false)
        shouldRestartRef.current = false
      }

      recognition.start()
      return recognition
    }

    recognitionRef.current = createRecognition()
    setListening(true)
  }, [onResult])

  const stop = useCallback(() => {
    shouldRestartRef.current = false
    recognitionRef.current?.stop()
    setListening(false)
  }, [])

  return { listening, start, stop }
}