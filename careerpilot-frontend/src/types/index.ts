export interface User {
  id: string
  name: string
  email: string
  avatar?: string
  role: 'user' | 'premium'
  createdAt: string
}

export interface Resume {
  id: string
  name: string
  url: string
  thumbnail?: string
  uploadedAt: string
  version: number
  skills: string[]
  experience: Experience[]
  education: Education[]
  projects: Project[]
  certifications: Certification[]
}

export interface Experience {
  id: string
  company: string
  role: string
  startDate: string
  endDate?: string
  description: string
  skills: string[]
}

export interface Education {
  id: string
  institution: string
  degree: string
  field: string
  startDate: string
  endDate?: string
  gpa?: number
}

export interface Project {
  id: string
  name: string
  description: string
  technologies: string[]
  url?: string
}

export interface Certification {
  id: string
  name: string
  issuer: string
  date: string
  url?: string
}

export interface ATSScore {
  overall: number
  keywordMatch: number
  formatting: number
  grammar: number
  readability: number
  industryMatch: number
  matchedKeywords: string[]
  missingKeywords: string[]
  sectionScores: SectionScore[]
  strengths: string[]
  weaknesses: string[]
  recommendations: string[]
}

export interface SectionScore {
  section: string
  score: number
  maxScore: number
}

export interface JobDescription {
  id: string
  title: string
  company: string
  location: string
  salary?: string
  summary: string
  requiredSkills: string[]
  preferredSkills: string[]
  experienceRequired: string
  education: string
  keywords: string[]
  softSkills: string[]
  responsibilities: string[]
  techStack: string[]
  matchPercentage?: number
}

export interface InterviewSession {
  id: string
  jobRole: string
  experienceLevel: string
  interviewType: 'technical' | 'behavioral' | 'mixed'
  difficulty: 'easy' | 'medium' | 'hard' | 'expert'
  duration: number
  language: string
  mode: 'voice' | 'text'
  status: 'pending' | 'in_progress' | 'completed'
  startedAt?: string
  completedAt?: string
  questions: InterviewQuestion[]
}

export interface InterviewQuestion {
  id: string
  question: string
  type: 'technical' | 'behavioral' | 'hr'
  userAnswer?: string
  feedback?: InterviewFeedback
  timestamp?: string
}

export interface InterviewFeedback {
  score: number
  technicalScore?: number
  communicationScore?: number
  confidenceScore?: number
  grammar?: number
  fluency?: number
  professionalism?: number
  strengths: string[]
  weaknesses: string[]
  suggestions: string[]
}

export interface LearningRoadmap {
  id: string
  goal: string
  timeline: string
  skills: LearningSkill[]
  courses: Course[]
  projects: Project[]
  certifications: Certification[]
  weeklyGoals: WeeklyGoal[]
}

export interface LearningSkill {
  name: string
  level: 'beginner' | 'intermediate' | 'advanced'
  progress: number
  resources: string[]
}

export interface Course {
  id: string
  name: string
  platform: string
  duration: string
  completed: boolean
  url?: string
}

export interface WeeklyGoal {
  week: number
  title: string
  completed: boolean
  tasks: string[]
}

export interface AnalyticsData {
  weeklyGrowth: number[]
  monthlyProgress: number[]
  interviewTrends: number[]
  resumeScores: number[]
  atsScores: number[]
  applicationsSent: number[]
  learningHours: number[]
  skillProgress: SkillProgress[]
}

export interface SkillProgress {
  name: string
  current: number
  target: number
}

export interface Notification {
  id: string
  type: 'job_alert' | 'interview_reminder' | 'learning_reminder' | 'resume_update' | 'ai_recommendation'
  title: string
  description: string
  read: boolean
  createdAt: string
}

export interface Document {
  id: string
  name: string
  type: 'resume' | 'cover_letter' | 'report' | 'certificate'
  url: string
  createdAt: string
  size: string
}
