import { cn } from '@/lib/utils'

interface SkeletonProps {
  className?: string
  variant?: 'text' | 'card' | 'circle' | 'chart'
}

export function Skeleton({ className, variant = 'text' }: SkeletonProps) {
  const variants = {
    text: 'h-4 w-full',
    card: 'h-32 w-full rounded-xl',
    circle: 'h-10 w-10 rounded-full',
    chart: 'h-44 w-full rounded-xl',
  }

  return <div className={cn('skeleton', variants[variant], className)} />
}

export function DashboardSkeleton() {
  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      <div className="flex gap-2"><Skeleton className="h-8 w-48" /><Skeleton className="h-8 w-32" /></div>
      <div className="grid grid-cols-6 gap-4">
        {Array.from({ length: 6 }).map((_, i) => <Skeleton key={i} variant="card" className="h-24" />)}
      </div>
      <div className="grid grid-cols-3 gap-6">
        <div className="col-span-2 space-y-6">
          <Skeleton variant="chart" className="h-60" />
          <Skeleton variant="chart" className="h-60" />
        </div>
        <Skeleton variant="chart" className="h-96" />
      </div>
    </div>
  )
}

export function FormSkeleton() {
  return (
    <div className="space-y-4 p-6">
      {Array.from({ length: 4 }).map((_, i) => (
        <div key={i}><Skeleton className="h-4 w-24 mb-2" /><Skeleton className="h-11 w-full rounded-lg" /></div>
      ))}
    </div>
  )
}
