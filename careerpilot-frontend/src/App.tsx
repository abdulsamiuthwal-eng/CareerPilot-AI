import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AppProviders } from '@/providers/app-providers'
import { AppLayout } from '@/components/layout/app-layout'
import { ProtectedRoute } from '@/components/common/protected-route'
import { ErrorBoundary } from '@/components/common/error-boundary'
import { SplashScreen } from '@/pages/splash/SplashScreen'
import { Onboarding } from '@/pages/onboarding/Onboarding'
import { Login } from '@/pages/auth/Login'
import { Register } from '@/pages/auth/Register'
import { EmailVerification } from '@/pages/auth/EmailVerification'
import { OTPVerification } from '@/pages/auth/OTPVerification'
import { ForgotPassword } from '@/pages/auth/ForgotPassword'
import { ResetPassword } from '@/pages/auth/ResetPassword'
import { PasswordSuccess } from '@/pages/auth/PasswordSuccess'
import { ResumeHubPage } from '@/pages/resume-hub/ResumeHub'
import { InterviewSimulatorPage } from '@/pages/interview-simulator/InterviewSimulator'
import { Dashboard } from '@/pages/dashboard/Dashboard'
import { JobMatchingPage } from '@/pages/job-matching/JobMatching'
import { ProfilePage } from '@/pages/profile/Profile'
import { SettingsPage } from '@/pages/settings/Settings'

function App() {
  return (
    <ErrorBoundary>
      <BrowserRouter>
        <AppProviders>
          <Routes>
            <Route path="/" element={<SplashScreen />} />
            <Route path="/onboarding" element={<Onboarding />} />

            <Route path="/auth/login" element={<Login />} />
            <Route path="/auth/register" element={<Register />} />
            <Route path="/auth/email-verification" element={<EmailVerification />} />
            <Route path="/auth/otp" element={<OTPVerification />} />
            <Route path="/auth/forgot-password" element={<ForgotPassword />} />
            <Route path="/auth/reset-password" element={<ResetPassword />} />
            <Route path="/auth/password-success" element={<PasswordSuccess />} />

            <Route element={<ProtectedRoute />}>
              <Route element={<AppLayout />}>
                <Route path="/dashboard" element={<Dashboard />} />
                <Route path="/resume-hub" element={<ResumeHubPage />} />
                <Route path="/job-matching" element={<JobMatchingPage />} />
                <Route path="/interview-simulator" element={<InterviewSimulatorPage />} />
                <Route path="/profile" element={<ProfilePage />} />
                <Route path="/settings" element={<SettingsPage />} />

                {/* Legacy redirects */}
                <Route path="/resume" element={<Navigate to="/resume-hub" replace />} />
                <Route path="/ats" element={<Navigate to="/resume-hub" replace />} />
                <Route path="/resume-builder" element={<Navigate to="/resume-hub" replace />} />
                <Route path="/cover-letter" element={<Navigate to="/resume-hub" replace />} />
                <Route path="/mock-interview" element={<Navigate to="/interview-simulator" replace />} />
                <Route path="/voice-interview" element={<Navigate to="/interview-simulator" replace />} />
                <Route path="/career-coach" element={<Navigate to="/interview-simulator" replace />} />
              </Route>
            </Route>

            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </AppProviders>
      </BrowserRouter>
    </ErrorBoundary>
  )
}

export default App
