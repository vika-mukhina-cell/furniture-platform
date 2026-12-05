import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.js'

export default function RequireStaff() {
  const { user, status } = useAuth()
  const location = useLocation()
  if (status === 'checking') return <p className="empty">Проверяем вход...</p>
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname + location.search }} />
  if (!(user.is_manager || user.role === 'manager' || user.role === 'admin')) {
    return <Navigate to="/forbidden" replace />
  }
  return <Outlet />
}
