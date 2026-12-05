import { useState } from 'react'
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.js'

function LoginPage() {
  const { user, login } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [form, setForm] = useState({ username: '', password: '' })
  const [error, setError] = useState(null)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const from = location.state?.from ?? '/'
  if (user !== null && !isSubmitting) return <Navigate to="/" replace />

  function handleChange(e) {
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }))
  }

  async function handleSubmit(e) {
    e.preventDefault()
    if (isSubmitting) return
    setIsSubmitting(true)
    setError(null)
    try {
      await login(form.username, form.password)
      navigate(from, { replace: true })
    } catch (error) {
      setError(error.status === 401 ? 'Неверное имя пользователя или пароль' : error.message)
      setIsSubmitting(false)
    }
  }

  return (
    <form className="checkout narrow" onSubmit={handleSubmit}>
      <h2>Вход</h2>
      {location.state?.from && <p>Чтобы продолжить, войдите в магазин.</p>}
      <label>
        Имя пользователя
        <input name="username" autoComplete="username" value={form.username} onChange={handleChange} required />
      </label>
      <label>
        Пароль
        <input name="password" type="password" autoComplete="current-password" value={form.password} onChange={handleChange} required />
      </label>
      {error && <p className="error">{error}</p>}
      <div className="cart-actions">
        <button type="submit" disabled={isSubmitting}>{isSubmitting ? 'Входим…' : 'Войти'}</button>
      </div>
      <p>Нет учётной записи? <Link to="/register" state={location.state}>Зарегистрироваться</Link></p>
    </form>
  )
}

export default LoginPage
