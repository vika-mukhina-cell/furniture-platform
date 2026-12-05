import { useState } from 'react'
import { useAuth } from '../context/AuthContext.js'
import FieldError from '../components/FieldError.jsx'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'

function ProfilePage() {
  const { user, updateProfile } = useAuth()
  const [form, setForm] = useState(() => ({ first_name: user?.first_name ?? '', last_name: user?.last_name ?? '', email: user?.email ?? '' }))
  const [errors, setErrors] = useState({})
  const [message, setMessage] = useState(null)
  const [pending, setPending] = useState(false)
  useDocumentTitle('Профиль')
  async function submit(event) {
    event.preventDefault()
    if (pending) return
    setPending(true)
    setMessage(null)
    setErrors({})
    try {
      const updated = await updateProfile(form)
      setForm({ first_name: updated.first_name, last_name: updated.last_name, email: updated.email })
      setMessage('Профиль сохранён.')
    } catch (error) {
      setErrors(error.data ?? {})
      if (!error.data || !Object.keys(error.data).length) setErrors({ detail: error.message })
    } finally { setPending(false) }
  }
  function change(event) {
    const { name, value } = event.target
    setForm(prev => ({ ...prev, [name]: value }))
    setErrors(prev => ({ ...prev, [name]: undefined }))
    setMessage(null)
  }
  return <form className="checkout narrow" onSubmit={submit}>
    <h2>Профиль</h2><p>Логин: {user?.username}</p>
    <label>Имя<input name="first_name" value={form.first_name} onChange={change} /><FieldError value={errors.first_name} /></label>
    <label>Фамилия<input name="last_name" value={form.last_name} onChange={change} /><FieldError value={errors.last_name} /></label>
    <label>Электронная почта<input type="email" name="email" value={form.email} onChange={change} /><FieldError value={errors.email} /></label>
    <FieldError value={errors.detail ?? errors.non_field_errors} />
    {message && <p className="success" role="status">{message}</p>}
    <button type="submit" disabled={pending}>{pending ? 'Сохраняем...' : 'Сохранить'}</button>
  </form>
}
export default ProfilePage
