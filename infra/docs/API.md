# CareerPilot AI — API Reference

Base URL (local development): `http://localhost:8000`  
API v1 Prefix: `/api/v1`

Interactive documentation served by FastAPI:
- **Swagger UI:** `/api/docs`
- **ReDoc:** `/api/redoc`
- **OpenAPI Schema:** `/api/openapi.json`

---

## System & Health Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/` | Application name, version, and docs link |
| `GET` | `/health` | Database and Redis connectivity health check |
| `GET` | `/api/v1/health` | Lightweight API v1 service health check |
| `GET` | `/api/v1/system/health/detailed` | Detailed database health monitor check |

---

## Authentication (`/api/v1/auth`)

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/api/v1/auth/register` | Register a new user account |
| `POST` | `/api/v1/auth/login` | Authenticate and receive access/refresh tokens |
| `POST` | `/api/v1/auth/refresh` | Refresh access token |
| `POST` | `/api/v1/auth/logout` | Invalidate active session |
| `POST` | `/api/v1/auth/verify-email` | Verify user email address |
| `POST` | `/api/v1/auth/resend-verification` | Resend email verification token |
| `POST` | `/api/v1/auth/forgot-password` | Request password reset token |
| `POST` | `/api/v1/auth/reset-password` | Complete password reset |
| `GET` | `/api/v1/auth/me` | Retrieve current user profile |
| `PATCH` | `/api/v1/auth/profile` | Update user profile details |
| `PATCH` | `/api/v1/auth/change-password` | Change account password |
| `PATCH` | `/api/v1/auth/change-email` | Update account email |
| `GET` | `/api/v1/auth/sessions` | List active user sessions |
| `DELETE` | `/api/v1/auth/sessions/{session_id}` | Revoke a specific session |
| `DELETE` | `/api/v1/auth/sessions` | Revoke all user sessions |
| `GET` | `/api/v1/auth/security` | Retrieve security settings |
| `PATCH` | `/api/v1/auth/security` | Update security settings |
| `GET` | `/api/v1/auth/notifications` | Retrieve notification preferences |
| `PATCH` | `/api/v1/auth/notifications` | Update notification preferences |

---

## Resume Management (`/api/v1/resume`)

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/api/v1/resume/upload` | Upload and parse a resume document |
| `GET` | `/api/v1/resume` | List user resumes |
| `GET` | `/api/v1/resume/{resume_id}` | Retrieve resume details |
| `PATCH` | `/api/v1/resume/{resume_id}` | Update resume metadata/content |
| `DELETE` | `/api/v1/resume/{resume_id}` | Delete a resume |
| `GET` | `/api/v1/resume/{resume_id}/download` | Download stored resume file |
| `GET` | `/api/v1/resume/{resume_id}/preview` | Preview resume document |
| `GET` | `/api/v1/resume/{resume_id}/metadata` | Retrieve parsed resume metadata |
| `GET` | `/api/v1/resume/{resume_id}/versions` | List saved resume versions |
| `POST` | `/api/v1/resume/{resume_id}/restore` | Restore a previous resume version |
| `POST` | `/api/v1/resume/search` | Search resumes |
| `GET` | `/api/v1/resume/{resume_id}/processing-status` | Check async resume processing status |

---

## ATS Analysis (`/api/v1/ats`)

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/api/v1/ats/analyze` | Score a resume against a job description |
| `POST` | `/api/v1/ats/job-description` | Parse and store job description requirements |
| `POST` | `/api/v1/ats/match` | Rank resumes against target roles |
| `GET` | `/api/v1/ats/report/{report_id}` | Retrieve a specific ATS report |
| `GET` | `/api/v1/ats/history` | List historical ATS reports |
| `GET` | `/api/v1/ats/skills` | List extracted skills and categories |
| `GET` | `/api/v1/ats/recommendations` | Retrieve resume improvement recommendations |
| `POST` | `/api/v1/ats/export` | Export ATS analysis report |

---

## AI Documents & Optimization (`/api/v1/ai`)

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/api/v1/ai/resume/review` | Generate AI feedback on a resume |
| `POST` | `/api/v1/ai/resume/optimize` | Optimize full resume content |
| `POST` | `/api/v1/ai/resume/rewrite` | Rewrite resume sections |
| `POST` | `/api/v1/ai/resume/tailor` | Tailor resume for a target job |
| `POST` | `/api/v1/ai/resume/summary` | Generate professional summary |
| `POST` | `/api/v1/ai/resume/bullets` | Optimize resume bullet points |
| `POST` | `/api/v1/ai/resume/projects` | Optimize project descriptions |
| `POST` | `/api/v1/ai/resume/skills` | Suggest and format resume skills |
| `POST` | `/api/v1/ai/cover-letter/generate` | Generate a tailored cover letter |
| `POST` | `/api/v1/ai/cover-letter/analyze` | Analyze an existing cover letter |
| `POST` | `/api/v1/ai/document/compare` | Compare two document versions |
| `GET` | `/api/v1/ai/history` | Retrieve AI generation history |
| `GET` | `/api/v1/ai/templates` | List available prompt templates |
| `GET` | `/api/v1/ai/templates/{template_name}` | Inspect prompt template details |

---

## AI Intelligence, Coaching & Interviews (`/api/v1/ai`)

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/api/v1/ai/chat` | Send a message to the AI career coach |
| `GET` | `/api/v1/ai/chat/history` | Retrieve coach conversation history |
| `DELETE` | `/api/v1/ai/chat/history/{session_id}` | Clear a chat session |
| `POST` | `/api/v1/ai/mock-interview/questions` | Generate mock interview questions |
| `POST` | `/api/v1/ai/mock-interview/evaluate` | Evaluate an interview answer |
| `POST` | `/api/v1/ai/mock-interview/results` | Compute overall interview results |
| `POST` | `/api/v1/ai/voice/stt` | Speech-to-text transcription |
| `POST` | `/api/v1/ai/voice/tts` | Text-to-speech synthesis |
| `POST` | `/api/v1/ai/rag/search` | Vector similarity search across indexed documents |
| `POST` | `/api/v1/ai/rag/index` | Index documents into vector store |
| `GET` | `/api/v1/ai/rag/collections` | List vector collections |
| `POST` | `/api/v1/ai/recommendations` | Generate personalized career recommendations |
| `POST` | `/api/v1/ai/learning-roadmap/generate` | Generate a learning roadmap |
| `POST` | `/api/v1/ai/learning-roadmap/skill-gap` | Identify skill gaps |
| `POST` | `/api/v1/ai/job-match/analyze` | Analyze job compatibility |
| `POST` | `/api/v1/ai/analytics/generate` | Generate career analytics summary |
