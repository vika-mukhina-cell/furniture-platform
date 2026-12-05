import FieldError from './FieldError.jsx'
import { useEffect, useState } from 'react'
import { fetchDeliveryZones } from '../api.js'
import { loadPromo } from '../utils/promoStorage.js'
import { formatPrice } from '../utils/format.js'
import { useAuth } from '../context/AuthContext.js'

function CheckoutForm({ total, isSubmitting, submitError, serverErrors = {}, onSubmit, onCancel }) {
  const { user } = useAuth()
  const [form, setForm] = useState(() => ({ full_name: [user?.first_name, user?.last_name].filter(Boolean).join(' '), phone: '', address: '', delivery_zone: '', assembly_required: false, promo_code: loadPromo(), comment: '' }))
  const [zones, setZones] = useState(null)
  const [zoneError, setZoneError] = useState(null)
  const [attempt, setAttempt] = useState(0)
  const [errors, setErrors] = useState({})
  const [edited, setEdited] = useState({})
  useEffect(() => {
    let ignore = false
    fetchDeliveryZones().then(data => {
      if (!ignore) {
        const list = Array.isArray(data) ? data : data.results
        setZones(list ?? [])
        setForm(prev => ({ ...prev, delivery_zone: prev.delivery_zone || String(list?.[0]?.id ?? '') }))
      }
    }).catch(error => { if (!ignore) setZoneError(error.message) })
    return () => { ignore = true }
  }, [attempt])
  function change(event) {
    const { name, value, checked, type } = event.target
    setForm(prev => ({ ...prev, [name]: type === 'checkbox' ? checked : value }))
    setErrors(prev => ({ ...prev, [name]: undefined }))
    setEdited(prev => ({ ...prev, [name]: true }))
  }
  function handleSubmit(event) {
    event.preventDefault()
    if (isSubmitting) return
    const next = {}
    if (!form.full_name.trim()) next.full_name = 'Укажите ФИО'
    if (form.phone.replace(/\D/g, '').length < 10) next.phone = 'Укажите корректный телефон'
    if (!form.address.trim()) next.address = 'Укажите адрес'
    if (!form.delivery_zone) next.delivery_zone = 'Выберите зону доставки'
    setErrors(next)
    setEdited({})
    if (Object.keys(next).length === 0) onSubmit({ ...form, delivery_zone: Number(form.delivery_zone) })
  }
  const zone = zones?.find(item => String(item.id) === form.delivery_zone)
  const delivery = total >= 50000 ? 0 : Number(zone?.price ?? 0)
  const assembly = form.assembly_required ? Math.round(total * 10) / 100 : 0
  const showError = name => <FieldError value={errors[name] ?? (edited[name] ? null : serverErrors[name])} />
  return (
    <form className="checkout narrow" onSubmit={handleSubmit}>
      <h2>Оформление заказа</h2>
      <label>ФИО получателя<input name="full_name" value={form.full_name} onChange={change} maxLength={200} required />{showError('full_name')}</label>
      <label>Телефон<input name="phone" type="tel" value={form.phone} onChange={change} maxLength={30} required />{showError('phone')}</label>
      <label>Адрес доставки<input name="address" value={form.address} onChange={change} maxLength={300} required />{showError('address')}</label>
      {zones === null && !zoneError && <p>Загрузка зон доставки...</p>}
      {zoneError && <p className="error">{zoneError} <button type="button" onClick={() => { setZoneError(null); setAttempt(prev => prev + 1) }}>Повторить</button></p>}
      <label>Зона доставки<select name="delivery_zone" value={form.delivery_zone} onChange={change} required><option value="">Выберите зону</option>{zones?.map(item => <option value={item.id} key={item.id}>{item.name} — {formatPrice(item.price)}</option>)}</select>{showError('delivery_zone')}</label>
      <label><input name="assembly_required" type="checkbox" checked={form.assembly_required} onChange={change} /> Нужна сборка (10%){showError('assembly_required')}</label>
      <label>Промокод<input name="promo_code" value={form.promo_code} onChange={change} maxLength={50} />{showError('promo_code')}</label>
      <label>Комментарий<textarea name="comment" value={form.comment} onChange={change} />{showError('comment')}</label>
      <p>Товары: {formatPrice(total)}</p><p>Доставка: {formatPrice(delivery)}</p><p>Сборка: {formatPrice(assembly)}</p>
      <p className="cart-total">Предварительно: {formatPrice(total + delivery + assembly)}</p>
      <p>Промокод и итоговую стоимость проверит сервер при оформлении. От 50 000 ₽ доставка бесплатная.</p>
      {submitError && <p className="error" role="alert">{submitError}</p>}
      <div className="cart-actions"><button type="button" onClick={onCancel}>Назад</button><button type="submit" disabled={isSubmitting || !zones?.length}>{isSubmitting ? 'Оформляем...' : 'Подтвердить заказ'}</button></div>
    </form>
  )
}
export default CheckoutForm
