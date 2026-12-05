import axios, { AxiosError, type InternalAxiosRequestConfig } from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = localStorage.getItem('access_token')
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean }

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      try {
        const refresh = localStorage.getItem('refresh_token')
        if (refresh) {
          const { data } = await axios.post(`${API_BASE_URL}/auth/refresh`, { refresh_token: refresh })
          localStorage.setItem('access_token', data.access_token)
          if (data.refresh_token) {
            localStorage.setItem('refresh_token', data.refresh_token)
          }
          if (originalRequest.headers) {
            originalRequest.headers.Authorization = `Bearer ${data.access_token}`
          }
          return api(originalRequest)
        }
      } catch {
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        window.location.href = '/auth/login'
      }
    }
    return Promise.reject(error)
  }
)

export default api

export const authApi = {
  login: (data: { email: string; password: string }) => api.post('/auth/login', data),
  register: (data: { full_name: string; email: string; password: string; accepted_terms: boolean }) => api.post('/auth/register', data),
  verifyEmail: (data: { email: string; code: string }) => api.post('/auth/verify-email', data),
  forgotPassword: (data: { email: string }) => api.post('/auth/forgot-password', data),
  resetPassword: (data: { token: string; password: string }) => api.post('/auth/reset-password', data),
  refreshToken: (data: { refresh_token: string }) => api.post('/auth/refresh', data),
  logout: () => api.post('/auth/logout'),
  getProfile: () => api.get('/auth/me'),
  updateProfile: (data: any) => api.patch('/auth/profile', data),
}

export const resumeApi = {
  upload: (formData: FormData) => api.post('/resume/upload', formData, { headers: { 'Content-Type': 'multipart/form-data' } }),
  getAll: (params?: any) => api.get('/resume', { params }),
  getById: (id: string) => api.get(`/resume/${id}`),
  delete: (id: string) => api.delete(`/resume/${id}`),
}

export const atsApi = {
  analyze: (resumeId: string, jobDescription?: string) => api.post('/ats/analyze', { resume_id: resumeId, jd_text: jobDescription }),
  getReports: (params?: any) => api.get('/ats/history', { params }),
  getReportById: (id: string) => api.get(`/ats/report/${id}`),
}

export const interviewApi = {
  create: (data: any) => api.post('/interviews', data),
  getQuestions: (id: string) => api.get(`/interviews/${id}/questions`),
  submitAnswer: (id: string, data: { question_id: string; answer: string }) => api.post(`/interviews/${id}/answer`, data),
  getResults: (id: string) => api.get(`/interviews/${id}/results`),
  getAll: (params?: any) => api.get('/interviews', { params }),
}

export const coachApi = {
  chat: (message: string, context?: any) => api.post('/coach/chat', { message, context }),
  getHistory: () => api.get('/coach/history'),
  deleteHistory: (id: string) => api.delete(`/coach/history/${id}`),
}

export const roadmapApi = {
  get: () => api.get('/roadmap'),
  update: (data: any) => api.patch('/roadmap', data),
  trackProgress: (data: { skill_id: string; progress: number }) => api.post('/roadmap/progress', data),
}

export const analyticsApi = {
  getDashboard: () => api.get('/analytics/dashboard'),
  getTrends: (period: string) => api.get(`/analytics/trends?period=${period}`),
  getSkills: () => api.get('/analytics/skills'),
}

export const documentsApi = {
  getAll: (params?: any) => api.get('/documents', { params }),
  generate: (data: { type: string; context: any }) => api.post('/documents/generate', data),
  delete: (id: string) => api.delete(`/documents/${id}`),
}

export const notificationsApi = {
  getAll: (params?: any) => api.get('/notifications', { params }),
  markRead: (id: string) => api.patch(`/notifications/${id}/read`),
  markAllRead: () => api.post('/notifications/mark-all-read'),
}

export const jobMatchingApi = {
  analyze: (data: { job_description: string }) => api.post('/job-matching/analyze', data),
  getMatches: () => api.get('/job-matching/matches'),
}

export const aiApi = {
  reviewResume: (data: { resume_id: string; config?: any }) => api.post('/ai/resume/review', data),
  rewriteResume: (data: { resume_id: string; tone?: string; config?: any }) => api.post('/ai/resume/rewrite', data),
  optimizeResume: (data: { resume_id: string; sections?: string[]; target_role?: string; industry?: string; config?: any }) => api.post('/ai/resume/optimize', data),
  tailorResume: (data: { resume_id: string; jd_text?: string; target_role?: string; config?: any }) => api.post('/ai/resume/tailor', data),
  generateSummary: (data: { resume_id: string; target_role?: string; experience_level?: string; variations?: number; config?: any }) => api.post('/ai/resume/summary', data),
  optimizeBullets: (data: { resume_id: string; section?: string; config?: any }) => api.post('/ai/resume/bullets', data),
  optimizeProjects: (data: { resume_id: string; config?: any }) => api.post('/ai/resume/projects', data),
  optimizeSkills: (data: { resume_id: string; target_role?: string; config?: any }) => api.post('/ai/resume/skills', data),
  generateCoverLetter: (data: { resume_id: string; company_name: string; role: string; jd_text?: string; hiring_manager?: string; tone?: string; config?: any }) => api.post('/ai/cover-letter/generate', data),
  analyzeCoverLetter: (data: { cover_letter_id: string; config?: any }) => api.post('/ai/cover-letter/analyze', data),
  compareDocuments: (data: { optimization_id: string }) => api.post('/ai/document/compare', data),
  getHistory: (params?: any) => api.get('/ai/history', { params }),
  getTemplates: (params?: any) => api.get('/ai/templates', { params }),
  getTemplateDetail: (name: string) => api.get(`/ai/templates/${name}`),
  // Intelligence endpoints
  chat: (data: { message: string; session_id?: string }) => api.post('/ai/chat', data),
  getChatHistory: (params?: any) => api.get('/ai/chat/history', { params }),
  deleteChatHistory: (sessionId: string) => api.delete(`/ai/chat/history/${sessionId}`),
  generateInterviewQuestions: (data: { job_role: string; experience_level?: string; difficulty?: string; interview_type?: string; skills?: string; num_questions?: number }) => api.post('/ai/mock-interview/questions', data),
  evaluateAnswer: (data: { question: string; question_type?: string; difficulty?: string; answer: string; expected_keywords?: string[] }) => api.post('/ai/mock-interview/evaluate', data),
  interviewResults: (data: { job_role: string; experience_level?: string; interview_type?: string; answers_evaluation: any[] }) => api.post('/ai/mock-interview/results', data),
  speechToText: (formData: FormData) => api.post('/ai/voice/stt', formData, { headers: { 'Content-Type': 'multipart/form-data' } }),
  textToSpeech: (data: { text: string; voice?: string; provider?: string }) => api.post('/ai/voice/tts', data),
  ragSearch: (data: { query: string; collection?: string; top_k?: number; use_hybrid?: boolean }) => api.post('/ai/rag/search', data),
  ragIndex: (formData: FormData) => api.post('/ai/rag/index', formData, { headers: { 'Content-Type': 'multipart/form-data' } }),
  getCollections: () => api.get('/ai/rag/collections'),
  getRecommendations: (data: any) => api.post('/ai/recommendations', data),
  generateRoadmap: (data: { target_role?: string; current_skills?: string; weekly_hours?: number; duration_weeks?: number }) => api.post('/ai/learning-roadmap/generate', data),
  analyzeSkillGap: (data: { current_skills: string; target_role: string }) => api.post('/ai/learning-roadmap/skill-gap', data),
  analyzeJobMatch: (data: { job_description: string; skills?: string; experience?: string }) => api.post('/ai/job-match/analyze', data),
  generateAnalytics: (data: any) => api.post('/ai/analytics/generate', data),
}
