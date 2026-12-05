import { useEffect, useState } from 'react'
import { Link, useLocation, useParams } from 'react-router-dom'
import { fetchOrder, cancelOrder } from '../api.js'
import { useCatalog } from '../context/CatalogContext.js'
import { formatPrice } from '../utils/format.js'
const dateFormat = new Intl.DateTimeFormat('ru-RU', { dateStyle: 'long', timeStyle: 'short' })
function OrderPage() {
  const { orderId } = useParams()
  const location = useLocation()
  const { retry } = useCatalog()
  const [cancelError, setCancelError] = useState(null)
  const [isCancelling, setIsCancelling] = useState(false)
  async function handleCancel() {
    if (isCancelling || !window.confirm('Отменить заказ?')) return
    setIsCancelling(true)
    setCancelError(null)
    try {
      const order = await cancelOrder(orderId)
      setResult({ orderId, order, error: null })
      retry()
    } catch (error) {
      setCancelError(error.message)
    } finally {
      setIsCancelling(false)
    }
  }
  const [result, setResult] = useState({ orderId: null, order: null, error: null })
  useEffect(() => {
    let ignore = false
    fetchOrder(orderId).then(order => { if (!ignore) setResult({ orderId, order, error: null }) }).catch(error => { if (!ignore) setResult({ orderId, order: null, error }) })
    return () => { ignore = true }
  }, [orderId])
  if (result.orderId !== orderId) return <p className="empty">Загрузка...</p>
  if (result.error) return <section className="details narrow"><h2>{result.error.status === 404 ? 'Заказ не найден' : 'Ошибка загрузки'}</h2><p>{result.error.message}</p><Link to="/orders">← Мои заказы</Link></section>
  const order = result.order
  return (
    <section className="details narrow">
      {location.state?.justPlaced && <p className="success">Спасибо, {order.full_name}! Заказ оформлен.</p>}
      <h2>Заказ №{order.id}</h2><p>{dateFormat.format(new Date(order.created_at))} · <b>{order.status_display}</b></p>
      <p>{order.full_name}, {order.phone}, {order.address}</p><p>Доставка: {order.delivery_zone_name}</p>
      <table className="order-items"><tbody>{order.items.map(item => <tr key={item.variant_id}><td>{item.title}<br />{item.material}, {item.color}</td><td>{item.quantity} шт.</td><td>{formatPrice(Number(item.price) * item.quantity)}</td></tr>)}</tbody></table>
      <p>Товары: {formatPrice(order.items_total)}</p><p>Доставка: {formatPrice(order.delivery_cost)}</p><p>Сборка: {formatPrice(order.assembly_cost)}</p><p>Скидка: {formatPrice(order.discount_amount)} {order.applied_promo ?? ''}</p>
      <p className="cart-total">Итого: {formatPrice(order.total_price)}</p>
      {order.status === 'new' && <button type="button" disabled={isCancelling} onClick={handleCancel}>{isCancelling ? 'Отменяем...' : 'Отменить заказ'}</button>}
      {cancelError && <p className="error" role="alert">{cancelError}</p>}
      <p><Link to="/orders">← Мои заказы</Link></p>
    </section>
  )
}
export default OrderPage
