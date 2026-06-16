import { useState, useEffect } from 'react'
import { ChevronLeft, ChevronRight, TrendingUp, IndianRupee, Target } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, LineChart, Line } from 'recharts'
import { getMonthDashboard } from '../api'

function Monthly() {
  const [date, setDate] = useState(() => new Date())
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  const year = date.getFullYear()
  const month = date.getMonth() + 1
  const monthLabel = date.toLocaleDateString('en-US', { month: 'long', year: 'numeric' })

  useEffect(() => {
    setLoading(true)
    getMonthDashboard(year, month).then(setData).finally(() => setLoading(false))
  }, [year, month])

  const changeMonth = (offset) => {
    const d = new Date(date)
    d.setMonth(d.getMonth() + offset)
    setDate(d)
  }

  const chartData = data?.daily_summaries?.map((d) => ({
    date: new Date(d.date).getDate(),
    completed: d.completed_habits,
    total: d.total_habits,
    rate: d.total_habits > 0 ? Math.round((d.completed_habits / d.total_habits) * 100) : 0,
    spent: d.total_spent,
  })) || []

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-800">Monthly Report</h1>
        <div className="flex items-center gap-3">
          <button onClick={() => changeMonth(-1)} className="p-2 rounded-lg hover:bg-gray-200 transition"><ChevronLeft size={20} /></button>
          <span className="font-medium text-gray-700 min-w-[180px] text-center">{monthLabel}</span>
          <button onClick={() => changeMonth(1)} className="p-2 rounded-lg hover:bg-gray-200 transition"><ChevronRight size={20} /></button>
        </div>
      </div>

      {loading ? (
        <div className="text-center py-20 text-gray-400">Loading...</div>
      ) : data ? (
        <>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-5">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-indigo-50 rounded-lg"><TrendingUp className="text-indigo-600" size={22} /></div>
                <div>
                  <p className="text-sm text-gray-500">Avg Completion</p>
                  <p className="text-2xl font-bold">{data.avg_completion_rate}%</p>
                </div>
              </div>
            </div>
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-5">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-amber-50 rounded-lg"><IndianRupee className="text-amber-600" size={22} /></div>
                <div>
                  <p className="text-sm text-gray-500">Total Spent</p>
                  <p className="text-2xl font-bold">₹{data.total_spent}</p>
                </div>
              </div>
            </div>
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-5">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-green-50 rounded-lg"><Target className="text-green-600" size={22} /></div>
                <div>
                  <p className="text-sm text-gray-500">Days Tracked</p>
                  <p className="text-2xl font-bold">{data.daily_summaries?.filter(d => d.completed_habits > 0).length || 0}/{data.daily_summaries?.length || 0}</p>
                </div>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-5">
            <h2 className="text-lg font-semibold text-gray-800 mb-4">Daily Completion Rate</h2>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Line type="monotone" dataKey="rate" stroke="#6366f1" strokeWidth={2} dot={{ fill: '#6366f1', r: 3 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>

          <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-5">
            <h2 className="text-lg font-semibold text-gray-800 mb-4">Daily Spending</h2>
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="spent" fill="#f59e0b" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="bg-white rounded-xl shadow-sm border border-gray-100">
            <h2 className="text-lg font-semibold text-gray-800 p-5 pb-0">Daily Breakdown</h2>
            <div className="divide-y divide-gray-100">
              {data.daily_summaries?.filter(d => d.completed_habits > 0 || d.total_spent > 0).map((d) => {
                const pct = d.total_habits > 0 ? Math.round((d.completed_habits / d.total_habits) * 100) : 0
                return (
                  <div key={d.date} className="flex items-center justify-between p-4 hover:bg-gray-50 transition">
                    <div>
                      <p className="font-medium text-gray-800">{new Date(d.date).toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })}</p>
                      <p className="text-xs text-gray-400">{d.completed_habits}/{d.total_habits} habits</p>
                    </div>
                    <div className="flex items-center gap-4">
                      <span className="text-sm font-semibold text-green-600">{pct}%</span>
                      {d.total_spent > 0 && <span className="text-sm font-semibold text-amber-600">₹{d.total_spent}</span>}
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        </>
      ) : (
        <p className="text-gray-400 text-center py-10">No data for this month.</p>
      )}
    </div>
  )
}

export default Monthly
