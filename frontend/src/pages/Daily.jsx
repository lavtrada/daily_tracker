import { useState, useEffect } from 'react'
import { ChevronLeft, ChevronRight } from 'lucide-react'
import { getDayDashboard } from '../api'
import DayView from '../components/DayView'

function Daily() {
  const [currentDate, setCurrentDate] = useState(() => new Date())
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  const dateStr = currentDate.toISOString().split('T')[0]

  useEffect(() => {
    setLoading(true)
    getDayDashboard(dateStr).then(setData).finally(() => setLoading(false))
  }, [dateStr])

  const refresh = () => {
    setLoading(true)
    getDayDashboard(dateStr).then(setData).finally(() => setLoading(false))
  }

  const changeDay = (offset) => {
    const d = new Date(currentDate)
    d.setDate(d.getDate() + offset)
    setCurrentDate(d)
  }

  const isToday = dateStr === new Date().toISOString().split('T')[0]

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-800">Daily View</h1>
        <div className="flex items-center gap-3">
          <button onClick={() => changeDay(-1)} className="p-2 rounded-lg hover:bg-gray-200 transition"><ChevronLeft size={20} /></button>
          <span className="font-medium text-gray-700 min-w-[140px] text-center">
            {currentDate.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })}
            {isToday && <span className="ml-2 text-xs bg-indigo-100 text-indigo-700 px-2 py-0.5 rounded-full">Today</span>}
          </span>
          <button onClick={() => changeDay(1)} className="p-2 rounded-lg hover:bg-gray-200 transition" disabled={isToday}><ChevronRight size={20} /></button>
        </div>
      </div>

      {loading ? (
        <div className="text-center py-20 text-gray-400">Loading...</div>
      ) : data ? (
        <DayView data={data} onRefresh={refresh} />
      ) : (
        <p className="text-gray-400 text-center py-10">No data for this date.</p>
      )}
    </div>
  )
}

export default Daily
