import { useState, useEffect } from 'react'
import { Plus, Trash2, GripVertical, Users } from 'lucide-react'
import { getHabits, createHabit, updateHabit, deleteHabit, getUsers, getAssignments, assignHabit, unassignHabit } from '../api'

function AssignModal({ habitId, onClose }) {
  const [users, setUsers] = useState([])
  const [assigned, setAssigned] = useState(new Set())
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([getUsers(), getAssignments(habitId)]).then(([allUsers, assignments]) => {
      setUsers(allUsers)
      setAssigned(new Set(assignments.map(a => a.user_id)))
      setLoading(false)
    })
  }, [habitId])

  const toggle = async (userId) => {
    if (assigned.has(userId)) {
      await unassignHabit(habitId, userId)
      assigned.delete(userId)
    } else {
      const result = await assignHabit(habitId, [userId])
      setAssigned(new Set(result.map(a => a.user_id)))
      return
    }
    setAssigned(new Set(assigned))
  }

  if (loading) return null

  return (
    <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50" onClick={onClose}>
      <div className="bg-white rounded-xl shadow-xl p-6 w-full max-w-md mx-4" onClick={e => e.stopPropagation()}>
        <h3 className="text-lg font-semibold text-gray-800 mb-4">Assign to Users</h3>
        <div className="space-y-2 max-h-64 overflow-y-auto">
          {users.map(u => (
            <label key={u.id} className="flex items-center gap-3 p-2 hover:bg-gray-50 rounded-lg cursor-pointer">
              <input
                type="checkbox"
                checked={assigned.has(u.id)}
                onChange={() => toggle(u.id)}
                className="w-4 h-4 text-indigo-600 rounded"
              />
              <div>
                <p className="text-sm font-medium text-gray-800">{u.username}</p>
                <p className="text-xs text-gray-400">{u.email}{u.whatsapp_number ? ` (${u.whatsapp_number})` : ''}</p>
              </div>
            </label>
          ))}
        </div>
        <button onClick={onClose} className="mt-4 w-full bg-gray-100 text-gray-700 py-2 rounded-lg text-sm font-medium hover:bg-gray-200 transition">Close</button>
      </div>
    </div>
  )
}

function Habits() {
  const [habits, setHabits] = useState([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [assignHabitId, setAssignHabitId] = useState(null)
  const [form, setForm] = useState({ name: '', scheduled_time: '', question: '', order_index: 0 })

  useEffect(() => {
    getHabits().then(setHabits).finally(() => setLoading(false))
  }, [])

  const handleCreate = async (e) => {
    e.preventDefault()
    await createHabit({ ...form, order_index: habits.length + 1 })
    setShowForm(false)
    setForm({ name: '', scheduled_time: '', question: '', order_index: 0 })
    getHabits().then(setHabits)
  }

  const handleDelete = async (id) => {
    await deleteHabit(id)
    getHabits().then(setHabits)
  }

  if (loading) return <div className="text-center py-20 text-gray-400">Loading...</div>

  return (
    <div className="space-y-6">
      {assignHabitId && <AssignModal habitId={assignHabitId} onClose={() => setAssignHabitId(null)} />}

      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-800">Manage Habits</h1>
        <button onClick={() => setShowForm(!showForm)} className="flex items-center gap-1.5 bg-indigo-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-indigo-700 transition">
          <Plus size={18} /> Add Habit
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleCreate} className="bg-white rounded-xl shadow-sm border border-gray-100 p-5 space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Habit Name</label>
            <input value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400" placeholder="e.g., Wake Up" required />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Time</label>
            <input type="time" value={form.scheduled_time} onChange={e => setForm({ ...form, scheduled_time: e.target.value })} className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400" required />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Question (for WhatsApp)</label>
            <input value={form.question} onChange={e => setForm({ ...form, question: e.target.value })} className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400" placeholder="e.g., Did you wake up at 7 AM?" required />
          </div>
          <div className="flex gap-2">
            <button type="submit" className="bg-indigo-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-indigo-700 transition">Save</button>
            <button type="button" onClick={() => setShowForm(false)} className="text-gray-600 px-4 py-2 rounded-lg text-sm font-medium hover:bg-gray-100 transition">Cancel</button>
          </div>
        </form>
      )}

      <div className="bg-white rounded-xl shadow-sm border border-gray-100">
        {habits.length === 0 ? (
          <p className="text-gray-400 text-center py-10">No habits yet. Add your first habit!</p>
        ) : (
          <div className="divide-y divide-gray-100">
            {habits.map((habit) => (
              <div key={habit.id} className="flex items-center justify-between p-4 hover:bg-gray-50 transition">
                <div className="flex items-center gap-3">
                  <GripVertical className="text-gray-300 shrink-0" size={18} />
                  <div>
                    <p className="font-medium text-gray-800">{habit.name}</p>
                    <p className="text-xs text-gray-400">{habit.scheduled_time} — {habit.question}</p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <button onClick={() => setAssignHabitId(habit.id)} className="p-1.5 text-gray-400 hover:text-indigo-500 hover:bg-indigo-50 rounded-lg transition" title="Assign to users">
                    <Users size={16} />
                  </button>
                  <span className={`text-xs px-2 py-1 rounded-full ${habit.is_active ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-500'}`}>
                    {habit.is_active ? 'Active' : 'Inactive'}
                  </span>
                  <button onClick={() => handleDelete(habit.id)} className="p-1.5 text-gray-400 hover:text-red-500 hover:bg-red-50 rounded-lg transition">
                    <Trash2 size={16} />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default Habits
