import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.js'

function RequireAuth() {
  const { user, status } = useAuth()
  const location = useLocation()
  if (status === 'checking') return <p className="empty">Проверяем вход…</p>
  if (user === null) return <Navigate to="/login" replace state={{ from: location.pathname + location.search }} />
  return <Outlet />
}

export default RequireAuth
