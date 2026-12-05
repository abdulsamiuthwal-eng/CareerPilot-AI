import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { Toaster } from 'react-hot-toast'
import { AuthProvider } from './auth-provider'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000,
      retry: 2,
      refetchOnWindowFocus: false,
    },
  },
})

export function AppProviders({ children }: { children: React.ReactNode }) {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        {children}
        <Toaster
          position="top-right"
          toastOptions={{
            duration: 4000,
            style: {
              background: '#1C1C1C',
              color: '#F8F6F2',
              borderRadius: '12px',
              border: '1px solid rgba(255,255,255,0.06)',
              fontSize: '14px',
            },
            success: { iconTheme: { primary: '#10B981', secondary: '#F8F6F2' } },
            error: { iconTheme: { primary: '#DC2626', secondary: '#F8F6F2' } },
          }}
        />
      </AuthProvider>
    </QueryClientProvider>
  )
}
