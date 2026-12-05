import FieldError from '../components/FieldError.jsx'
import { useState } from 'react'
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.js'

const initialForm = { username: '', email: '', password: '', password2: '' }

function RegisterPage() {
  const { user, register } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [form, setForm] = useState(initialForm)
  const [error, setError] = useState(null)
  const [fieldErrors, setFieldErrors] = useState({})
  const [isSubmitting, setIsSubmitting] = useState(false)
  if (user !== null && !isSubmitting) return <Navigate to="/" replace />

  function handleChange(e) {
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }))
    setFieldErrors(prev => ({ ...prev, [e.target.name]: undefined }))
  }

  async function handleSubmit(e) {
    e.preventDefault()
    if (isSubmitting) return
    if (form.password !== form.password2) {
      setFieldErrors({ password2: 'Пароли не совпадают' })
      return
    }
    setIsSubmitting(true)
    setError(null)
    setFieldErrors({})
    try {
      await register({ username: form.username, email: form.email, password: form.password })
      navigate(location.state?.from ?? '/', { replace: true })
    } catch (error) {
      const data = error.data ?? {}
      setFieldErrors(data)
      const known = ['username', 'email', 'password', 'password2']
      const extra = Object.keys(data).filter(key => !known.includes(key))
      setError(extra.length || !Object.keys(data).length ? error.message : null)
      setIsSubmitting(false)
    }
  }

  return (
    <form className="checkout narrow" onSubmit={handleSubmit}>
      <h2>Регистрация</h2>
      <label>
        Имя пользователя
        <input name="username" autoComplete="username" value={form.username} onChange={handleChange} required />
        <FieldError value={fieldErrors.username} />
      </label>
      <label>
        Электронная почта
        <input name="email" type="email" value={form.email} onChange={handleChange} />
        <FieldError value={fieldErrors.email} />
      </label>
      <label>
        Пароль
        <input name="password" type="password" autoComplete="new-password" value={form.password} onChange={handleChange} required />
        <FieldError value={fieldErrors.password} />
      </label>
      <label>
        Пароль ещё раз
        <input name="password2" type="password" autoComplete="new-password" value={form.password2} onChange={handleChange} required />
        <FieldError value={fieldErrors.password2} />
      </label>
      {error && <p className="error">{error}</p>}
      <div className="cart-actions">
        <button type="submit" disabled={isSubmitting}>{isSubmitting ? 'Регистрируем…' : 'Зарегистрироваться'}</button>
      </div>
      <p>Уже есть учётная запись? <Link to="/login" state={location.state}>Войти</Link></p>
    </form>
  )
}

export default RegisterPage
