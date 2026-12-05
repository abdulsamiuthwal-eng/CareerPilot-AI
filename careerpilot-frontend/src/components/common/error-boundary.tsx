import { Component, type ErrorInfo, type ReactNode } from 'react'
import { Button } from '@/components/ui'

interface Props { children: ReactNode }
interface State { hasError: boolean; error?: Error }

export class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false }

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error }
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error('ErrorBoundary caught:', error, info)
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen bg-soft-ivory flex items-center justify-center p-8">
          <div className="text-center max-w-md">
            <div className="w-16 h-16 rounded-2xl bg-crimson/10 flex items-center justify-center mx-auto mb-6">
              <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#DC2626" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="12" cy="12" r="10"/><line x1="12" x2="12" y1="8" y2="12"/><line x1="12" x2="12.01" y1="16" y2="16"/>
              </svg>
            </div>
            <h1 className="text-2xl font-bold text-charcoal mb-2">Something went wrong</h1>
            <p className="text-text-secondary text-sm mb-6">An unexpected error occurred. Please try refreshing the page.</p>
            <div className="flex justify-center gap-3">
              <Button onClick={() => window.location.reload()}>Refresh Page</Button>
              <Button variant="secondary" onClick={() => window.location.href = '/'}>Go Home</Button>
            </div>
          </div>
        </div>
      )
    }
    return this.props.children
  }
}
