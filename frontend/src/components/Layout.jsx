import { NavLink, Outlet } from 'react-router-dom'
import { Astroid, LayoutDashboard, Lightbulb, Upload, Zap } from 'lucide-react'

const links = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/upload', label: 'Upload a bill', icon: Upload },
  { to: '/insights', label: 'Insights', icon: Lightbulb },
  { to: '/assistant', label: 'Assistant', icon: Astroid },
]

export default function Layout() {
  return (
    <div className="flex min-h-screen bg-zinc-50 text-slate-900">
      <aside className="hidden w-64 shrink-0 flex-col bg-slate-800 p-5 md:flex">
        <div className="mb-8 flex items-center gap-2 text-white">
          <span className="rounded-lg bg-amber-500 p-1.5">
            <Zap size={21} />
          </span>
          <span className="text-sm font-semibold">WattWise Bill Analyser</span>
        </div>

        <nav className="flex flex-col gap-1">
          {links.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition ${
                  isActive
                    ? 'bg-amber-500/15 text-amber-400'
                    : 'text-slate-400 hover:bg-slate-800 hover:text-white'
                }`
              }
            >
              <Icon size={23} />
              {label}
            </NavLink>
          ))}
        </nav>
      </aside>

      <main className="flex-1 overflow-y-auto p-6 md:p-10">
        <Outlet />
      </main>
    </div>
  )
}