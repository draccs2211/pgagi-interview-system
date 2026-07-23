import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 60000,
})

api.interceptors.response.use(
  (res) => res,
  (err) => {
    const msg = err.response?.data?.detail || err.message || 'Something went wrong'
    return Promise.reject(new Error(msg))
  }
)

// Sessions
export const createSession = (formData) =>
  api.post('/sessions/create', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })

// Interview
export const getNextQuestion = (sessionId) =>
  api.get(`/interview/${sessionId}/next-question`)

export const submitAnswer = (payload) =>
  api.post('/interview/submit-answer', payload)

export const getSessionState = (sessionId) =>
  api.get(`/interview/${sessionId}/state`)

// Reports
export const generateReport = (sessionId) =>
  api.post(`/reports/${sessionId}/generate`)

// Health
export const checkHealth = () => api.get('/health')
