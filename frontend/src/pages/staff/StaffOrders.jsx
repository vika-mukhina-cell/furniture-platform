import { useCallback, useState } from 'react'
import { useSearchParams } from 'react-router'
import { staffOrders, staffOrderStatus } from '../../api.js'
import { useResource } from '../../hooks/useResource.js'
import { useDocumentTitle } from '../../hooks/useDocumentTitle.js'
import { formatPrice } from '../../utils/format.js'
import { useCatalog } from '../../context/CatalogContext.js'
const STATUSES = [['new','Новый'],['processing','В обработке'],['shipped','Отправлен'],['completed','Завершён'],['cancelled','Отменён']]
export default function StaffOrders() {
  useDocumentTitle('Управление заказами')
  const [params, setParams] = useSearchParams()
  const filter = params.get('status') ?? ''
  const load = useCallback(() => staffOrders(filter), [filter])
  const { data, error, loading, retry } = useResource(load, filter)
  const { retry: refreshCatalog } = useCatalog()
  const [pending, setPending] = useState(null)
  const [message, setMessage] = useState('')
  async function change(id, value) {
    if (pending !== null || !value) return
    if (value === 'cancelled' && !window.confirm('Отменить заказ и вернуть товары на склад?')) return
    setPending(id); setMessage('')
    try { await staffOrderStatus(id, value); retry(); refreshCatalog() } catch (e) { setMessage(e.message) } finally { setPending(null) }
  }
  return <section className="staff-panel"><h1>Заказы</h1><label>Статус <select value={filter} onChange={e => setParams(e.target.value ? { status: e.target.value } : {})}><option value="">Все статусы</option>{STATUSES.map(([value,label]) => <option key={value} value={value}>{label}</option>)}</select></label>
    {loading && <p>Загрузка заказов…</p>}{error && <p className="error">{error.message} <button onClick={retry}>Повторить</button></p>}{message && <p className="error" role="alert">{message}</p>}
    {data?.length === 0 && <p>Заказов нет.</p>}{data?.map(order => <article className="staff-tile" key={order.id}><h2>Заказ №{order.id} — {order.status_display}</h2><p>{order.full_name} ({order.username}) · {order.phone}</p><p>{order.address} · {order.delivery_zone_name}{order.assembly_required ? ' · Сборка' : ''}</p><ul>{order.items.map((item, index) => <li key={index}>{item.title} — {item.material}, {item.color} × {item.quantity}</li>)}</ul><p>Итого: {formatPrice(order.total_price)}</p>{order.allowed_statuses.length > 0 && <label>Изменить статус<select value="" disabled={pending !== null} onChange={e => change(order.id,e.target.value)}><option value="">Выберите действие</option>{order.allowed_statuses.map(s => <option key={s.value} value={s.value}>{s.label}</option>)}</select></label>}</article>)}
  </section>
}
