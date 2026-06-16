import { CheckCircle2, XCircle, Clock, IndianRupee, AlertTriangle } from 'lucide-react'
import { createResponse } from '../api'

function DayView({ data, onRefresh }) {
  if (!data) return null

  const completedPct = data.total_habits > 0
    ? Math.round((data.completed_habits / data.total_habits) * 100)
    : 0

  const hasCarriedOver = data.carried_over_habits?.length > 0

  const handleResponse = async (habitId, completed) => {
    await createResponse({ habit_id: habitId, completed })
    if (onRefresh) onRefresh()
  }

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-3 gap-4">
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-4 text-center">
          <p className="text-sm text-gray-500">Completed</p>
          <p className="text-2xl font-bold text-indigo-600">{data.completed_habits}/{data.total_habits}</p>
        </div>
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-4 text-center">
          <p className="text-sm text-gray-500">Rate</p>
          <p className="text-2xl font-bold text-green-600">{completedPct}%</p>
        </div>
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-4 text-center">
          <p className="text-sm text-gray-500">Spent</p>
          <p className="text-2xl font-bold text-amber-600">₹{data.total_spent}</p>
        </div>
      </div>

      {hasCarriedOver && (
        <div className="bg-amber-50 rounded-xl border border-amber-200">
          <div className="flex items-center gap-2 px-4 pt-3 pb-1">
            <AlertTriangle className="text-amber-600" size={18} />
            <p className="text-sm font-semibold text-amber-800">Unfinished from yesterday</p>
          </div>
          <div className="divide-y divide-amber-100">
            {data.carried_over_habits?.map((h) => (
              <div key={h.habit_id} className="flex items-center justify-between px-4 py-3 hover:bg-amber-100/50 transition">
                <div className="flex items-center gap-3">
                  <Clock className="text-amber-500 shrink-0" size={22} />
                  <div>
                    <p className="font-medium text-amber-900">{h.habit?.name}</p>
                    <p className="text-xs text-amber-600">{h.habit?.scheduled_time} — {h.habit?.question}</p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-xs text-amber-700 bg-amber-100 px-2.5 py-1 rounded-full">Carried over</span>
                  <button onClick={() => handleResponse(h.habit_id, true)} className="p-1.5 bg-green-100 text-green-700 rounded-lg hover:bg-green-200 transition" title="Mark complete">
                    <CheckCircle2 size={18} />
                  </button>
                  <button onClick={() => handleResponse(h.habit_id, false)} className="p-1.5 bg-red-100 text-red-500 rounded-lg hover:bg-red-200 transition" title="Mark not completed">
                    <XCircle size={18} />
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="bg-white rounded-xl shadow-sm border border-gray-100">
        <div className="divide-y divide-gray-100">
          {data.habits?.map((h) => (
            <div key={h.habit_id} className="flex items-center justify-between p-4 hover:bg-gray-50 transition">
              <div className="flex items-center gap-3">
                {h.completed === true ? (
                  <CheckCircle2 className="text-green-500 shrink-0" size={22} />
                ) : h.completed === false ? (
                  <XCircle className="text-red-400 shrink-0" size={22} />
                ) : (
                  <Clock className="text-gray-300 shrink-0" size={22} />
                )}
                <div>
                  <p className="font-medium text-gray-800">{h.habit?.name}</p>
                  <p className="text-xs text-gray-400">{h.habit?.scheduled_time} — {h.habit?.question}</p>
                </div>
              </div>
              {h.amount_spent != null && (
                <span className="flex items-center gap-1 font-semibold text-amber-600">
                  <IndianRupee size={16} /> {h.amount_spent}
                </span>
              )}
              {h.completed === null && (
                <div className="flex items-center gap-1">
                  <span className="text-xs text-gray-400 bg-gray-100 px-2.5 py-1 rounded-full">Pending</span>
                  <button onClick={() => handleResponse(h.habit_id, true)} className="p-1.5 bg-green-100 text-green-700 rounded-lg hover:bg-green-200 transition" title="Mark complete">
                    <CheckCircle2 size={16} />
                  </button>
                  <button onClick={() => handleResponse(h.habit_id, false)} className="p-1.5 bg-red-100 text-red-500 rounded-lg hover:bg-red-200 transition" title="Mark not completed">
                    <XCircle size={16} />
                  </button>
                </div>
              )}
              {h.completed === true && (
                <span className="flex items-center gap-1 text-xs text-green-600 bg-green-50 px-2.5 py-1 rounded-full">
                  <CheckCircle2 size={14} /> Done
                </span>
              )}
              {h.completed === false && (
                <span className="flex items-center gap-1 text-xs text-red-500 bg-red-50 px-2.5 py-1 rounded-full">
                  <XCircle size={14} /> Skipped
                </span>
              )}
            </div>
          ))}
          {(!data.habits || data.habits.length === 0) && (
            <p className="text-gray-400 text-center py-8">No habits tracked for this day.</p>
          )}
        </div>
      </div>
    </div>
  )
}

export default DayView
