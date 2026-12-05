import { useState } from 'react'
import { Outlet } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Sidebar } from './sidebar'
import { TopBar } from './topbar'
import { FloatingAI } from './floating-ai'

export function AppLayout() {
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false)

  return (
    <div className="min-h-screen bg-[#0B0B0E] text-white relative overflow-x-hidden">
      {/* Ambient Glass Glow Orbs */}
      <div className="fixed top-[-10%] left-[-5%] w-[40vw] h-[40vw] rounded-full bg-ai-blue/10 blur-[140px] pointer-events-none z-0" />
      <div className="fixed bottom-[-10%] right-[-5%] w-[35vw] h-[35vw] rounded-full bg-purple-600/10 blur-[140px] pointer-events-none z-0" />
      <div className="fixed top-[40%] right-[25%] w-[25vw] h-[25vw] rounded-full bg-emerald-500/5 blur-[120px] pointer-events-none z-0" />

      {/* Sidebar Navigation */}
      <Sidebar
        collapsed={sidebarCollapsed}
        onToggle={() => setSidebarCollapsed(!sidebarCollapsed)}
      />

      {/* Main Content Area */}
      <motion.div
        animate={{ marginLeft: sidebarCollapsed ? 72 : 270 }}
        className="transition-[margin] duration-300 relative z-10 min-h-screen flex flex-col"
      >
        <TopBar />
        <main className="flex-1 p-6 md:p-8 max-w-7xl w-full mx-auto">
          <Outlet />
        </main>
      </motion.div>

      {/* Floating AI Assistant Trigger */}
      <FloatingAI />
    </div>
  )
}
