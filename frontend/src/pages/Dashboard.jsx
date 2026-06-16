import { useState, useEffect } from 'react'
import { CheckCircle2, XCircle, Clock, IndianRupee, TrendingUp, AlertTriangle } from 'lucide-react'
import { getTodayDashboard, getMonthDashboard, createResponse } from '../api'

function Dashboard() {
  const [today, setToday] = useState(null)
  const [month, setMonth] = useState(null)
  const [loading, setLoading] = useState(true)

  const refresh = () => {
    const now = new Date()
    Promise.all([
      getTodayDashboard(),
      getMonthDashboard(now.getFullYear(), now.getMonth() + 1),
    ]).then(([t, m]) => {
      setToday(t)
      setMonth(m)
    })
  }

  useEffect(refresh, [])

  const handleResponse = async (habitId, completed) => {
    await createResponse({ habit_id: habitId, completed })
    refresh()
  }

  if (loading) return <div className="text-center py-20 text-gray-400">Loading...</div>

  const completedPct = today?.total_habits > 0
    ? Math.round((today.completed_habits / today.total_habits) * 100)
    : 0

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-800">Today's Overview</h1>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-5">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-indigo-50 rounded-lg"><CheckCircle2 className="text-indigo-600" size={22} /></div>
            <div>
              <p className="text-sm text-gray-500">Completed</p>
              <p className="text-2xl font-bold">{today?.completed_habits || 0}<span className="text-sm text-gray-400 font-normal">/{today?.total_habits || 0}</span></p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-5">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-green-50 rounded-lg"><TrendingUp className="text-green-600" size={22} /></div>
            <div>
              <p className="text-sm text-gray-500">Completion Rate</p>
              <p className="text-2xl font-bold">{completedPct}%</p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-5">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-amber-50 rounded-lg"><IndianRupee className="text-amber-600" size={22} /></div>
            <div>
              <p className="text-sm text-gray-500">Today Spent</p>
              <p className="text-2xl font-bold">₹{today?.total_spent || 0}</p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-5">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-blue-50 rounded-lg"><Clock className="text-blue-600" size={22} /></div>
            <div>
              <p className="text-sm text-gray-500">Month Avg</p>
              <p className="text-2xl font-bold">{month?.avg_completion_rate || 0}%</p>
            </div>
          </div>
        </div>
      </div>

      {today?.carried_over_habits?.length > 0 && (
        <div className="bg-amber-50 rounded-xl border border-amber-200 p-4">
          <div className="flex items-center gap-2 mb-2">
            <AlertTriangle className="text-amber-600" size={18} />
            <p className="font-semibold text-amber-800">Unfinished from yesterday</p>
          </div>
          <div className="space-y-2">
            {today.carried_over_habits.map((h) => (
              <div key={h.habit_id} className="flex items-center justify-between p-2 rounded-lg bg-amber-100/50">
                <div className="flex items-center gap-2">
                  <Clock className="text-amber-500" size={18} />
                  <p className="font-medium text-amber-900">{h.habit?.name}</p>
                </div>
                <div className="flex items-center gap-1">
                  <span className="text-xs text-amber-700 bg-amber-100 px-2 py-1 rounded-full">Carried over</span>
                  <button onClick={() => handleResponse(h.habit_id, true)} className="p-1 bg-green-100 text-green-700 rounded hover:bg-green-200 transition" title="Mark complete">
                    <CheckCircle2 size={16} />
                  </button>
                  <button onClick={() => handleResponse(h.habit_id, false)} className="p-1 bg-red-100 text-red-500 rounded hover:bg-red-200 transition" title="Mark not completed">
                    <XCircle size={16} />
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-5">
        <h2 className="text-lg font-semibold text-gray-800 mb-4">Habit Status</h2>
        <div className="space-y-3">
          {today?.habits?.map((h) => (
            <div key={h.habit_id} className="flex items-center justify-between p-3 rounded-lg border border-gray-100 hover:bg-gray-50 transition">
              <div className="flex items-center gap-3">
                {h.completed === true ? (
                  <CheckCircle2 className="text-green-500" size={20} />
                ) : h.completed === false ? (
                  <XCircle className="text-red-400" size={20} />
                ) : (
                  <Clock className="text-gray-300" size={20} />
                )}
                <div>
                  <p className="font-medium text-gray-800">{h.habit?.name}</p>
                  <p className="text-xs text-gray-400">{h.habit?.scheduled_time}</p>
                </div>
              </div>
              <div className="text-right flex items-center gap-2">
                {h.amount_spent != null && (
                  <span className="text-sm font-semibold text-amber-600">₹{h.amount_spent}</span>
                )}
                {h.completed === null && (
                  <>
                    <span className="text-xs text-gray-400 bg-gray-100 px-2 py-1 rounded-full">Pending</span>
                    <button onClick={() => handleResponse(h.habit_id, true)} className="p-1 bg-green-100 text-green-700 rounded hover:bg-green-200 transition" title="Mark complete">
                      <CheckCircle2 size={16} />
                    </button>
                    <button onClick={() => handleResponse(h.habit_id, false)} className="p-1 bg-red-100 text-red-500 rounded hover:bg-red-200 transition" title="Mark not completed">
                      <XCircle size={16} />
                    </button>
                  </>
                )}
                {h.completed === true && (
                  <span className="text-xs text-green-600 bg-green-50 px-2 py-1 rounded-full">Done</span>
                )}
                {h.completed === false && (
                  <span className="text-xs text-red-500 bg-red-50 px-2 py-1 rounded-full">Skipped</span>
                )}
              </div>
            </div>
          ))}
          {(!today?.habits || today.habits.length === 0) && (
            <p className="text-gray-400 text-center py-4">No habits configured yet.</p>
          )}
        </div>
      </div>

      {month && (
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-5">
          <h2 className="text-lg font-semibold text-gray-800 mb-2">Monthly Summary</h2>
          <p className="text-sm text-gray-500 mb-4">{month.month}</p>
          <div className="grid grid-cols-2 gap-4">
            <div className="text-center p-3 bg-indigo-50 rounded-lg">
              <p className="text-2xl font-bold text-indigo-600">{month.avg_completion_rate}%</p>
              <p className="text-xs text-gray-500">Avg Completion</p>
            </div>
            <div className="text-center p-3 bg-amber-50 rounded-lg">
              <p className="text-2xl font-bold text-amber-600">₹{month.total_spent}</p>
              <p className="text-xs text-gray-500">Total Spent</p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default Dashboard
