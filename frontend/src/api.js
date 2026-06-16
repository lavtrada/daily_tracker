import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(err)
  },
)

export const loginApi = (email, password) =>
  api.post('/auth/login', { email, password }).then(r => r.data)

export const registerApi = (data) =>
  api.post('/auth/register', data).then(r => r.data)

export const getMe = () =>
  api.get('/auth/me').then(r => r.data)

export const getHabits = () => api.get('/habits').then(r => r.data)

export const createHabit = (data) => api.post('/habits', data).then(r => r.data)

export const updateHabit = (id, data) => api.put(`/habits/${id}`, data).then(r => r.data)

export const deleteHabit = (id) => api.delete(`/habits/${id}`)

export const getTodayDashboard = () => api.get('/dashboard/today').then(r => r.data)

export const getDayDashboard = (date) => api.get('/dashboard/day', { params: { d: date } }).then(r => r.data)

export const getMonthDashboard = (year, month) =>
  api.get('/dashboard/month', { params: { year, month } }).then(r => r.data)

export const createResponse = (data) => api.post('/responses', data).then(r => r.data)

export const getUsers = () => api.get('/auth/users').then(r => r.data)

export const getAssignments = (habitId) => api.get(`/habits/${habitId}/assignments`).then(r => r.data)

export const assignHabit = (habitId, userIds) => api.post(`/habits/${habitId}/assign`, { user_ids: userIds }).then(r => r.data)

export const unassignHabit = (habitId, userId) => api.delete(`/habits/${habitId}/assign/${userId}`)
