import { create } from 'zustand'

export const useInterviewStore = create((set, get) => ({
  sessionId: null,
  candidateName: '',
  targetRole: '',
  status: 'idle', // idle | active | completed
  currentQuestion: null,
  questionsAsked: 0,
  totalQuestions: 5,
  isLoading: false,
  error: null,

  setSession: (sessionId, candidateName, targetRole) =>
    set({ sessionId, candidateName, targetRole, status: 'active' }),

  setCurrentQuestion: (question) =>
    set({ currentQuestion: question }),

  incrementProgress: () =>
    set((state) => ({ questionsAsked: state.questionsAsked + 1 })),

  setComplete: () =>
    set({ status: 'completed', currentQuestion: null }),

  setLoading: (isLoading) => set({ isLoading }),

  setError: (error) => set({ error }),

  reset: () =>
    set({
      sessionId: null,
      candidateName: '',
      targetRole: '',
      status: 'idle',
      currentQuestion: null,
      questionsAsked: 0,
      totalQuestions: 5,
      isLoading: false,
      error: null,
    }),
}))
