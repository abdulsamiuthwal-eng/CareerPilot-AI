import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '@/providers/auth-provider'

export function ProtectedRoute() {
  const { isAuthenticated, isLoading } = useAuth()

  if (isLoading) {
    return (
      <div className="min-h-screen bg-charcoal flex items-center justify-center">
        <div className="flex gap-2">
          {[1, 2, 3].map((i) => (
            <div key={i} className="w-3 h-3 rounded-full bg-ai-blue animate-bounce" style={{ animationDelay: `${i * 0.15}s` }} />
          ))}
        </div>
      </div>
    )
  }

  if (!isAuthenticated) return <Navigate to="/auth/login" replace />
  return <Outlet />
}
