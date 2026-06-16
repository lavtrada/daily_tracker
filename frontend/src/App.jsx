import { Routes, Route, NavLink, Navigate } from 'react-router-dom'
import { LayoutDashboard, ListChecks, CalendarDays, Settings, LogOut, User } from 'lucide-react'
import { useAuth } from './contexts/AuthContext'
import Dashboard from './pages/Dashboard'
import Habits from './pages/Habits'
import Monthly from './pages/Monthly'
import Daily from './pages/Daily'
import Login from './pages/Login'
import Register from './pages/Register'

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth()
  if (loading) return <div className="text-center py-20 text-gray-400">Loading...</div>
  if (!user) return <Navigate to="/login" replace />
  return children
}

function App() {
  const { user, logout } = useAuth()

  if (!user) {
    return (
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-5xl mx-auto px-4 h-16 flex items-center justify-between">
          <span className="text-xl font-bold text-indigo-600">Daily Tracker</span>
          <div className="flex items-center gap-2">
            <div className="flex gap-1">
              <NavLink to="/" end className={({ isActive }) => `flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm font-medium transition ${isActive ? 'bg-indigo-50 text-indigo-700' : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'}`}>
                <LayoutDashboard size={18} /> Today
              </NavLink>
              <NavLink to="/daily" className={({ isActive }) => `flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm font-medium transition ${isActive ? 'bg-indigo-50 text-indigo-700' : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'}`}>
                <CalendarDays size={18} /> Daily
              </NavLink>
              <NavLink to="/monthly" className={({ isActive }) => `flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm font-medium transition ${isActive ? 'bg-indigo-50 text-indigo-700' : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'}`}>
                <ListChecks size={18} /> Monthly
              </NavLink>
              <NavLink to="/habits" className={({ isActive }) => `flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm font-medium transition ${isActive ? 'bg-indigo-50 text-indigo-700' : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'}`}>
                <Settings size={18} /> Habits
              </NavLink>
            </div>
            <div className="ml-4 pl-4 border-l border-gray-200 flex items-center gap-3">
              <span className="text-sm text-gray-500 flex items-center gap-1">
                <User size={14} /> {user.username}
              </span>
              <button onClick={logout} className="flex items-center gap-1 text-sm text-gray-500 hover:text-red-500 transition">
                <LogOut size={16} /> Logout
              </button>
            </div>
          </div>
        </div>
      </nav>

      <main className="max-w-5xl mx-auto px-4 py-6">
        <Routes>
          <Route path="/" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
          <Route path="/daily" element={<ProtectedRoute><Daily /></ProtectedRoute>} />
          <Route path="/monthly" element={<ProtectedRoute><Monthly /></ProtectedRoute>} />
          <Route path="/habits" element={<ProtectedRoute><Habits /></ProtectedRoute>} />
        </Routes>
      </main>
    </div>
  )
}

export default App
