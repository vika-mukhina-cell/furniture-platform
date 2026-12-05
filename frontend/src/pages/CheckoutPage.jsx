import { useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { createOrder } from '../api.js'
import CatalogStatus from '../components/CatalogStatus.jsx'
import CheckoutForm from '../components/CheckoutForm.jsx'
import { useCart } from '../context/CartContext.js'
import { useCatalog } from '../context/CatalogContext.js'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
function CheckoutPage() {
  const { lines, total, clearCart, unavailable } = useCart()
  const { status, retry } = useCatalog()
  const navigate = useNavigate()
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [submitError, setSubmitError] = useState(null)
  const [serverErrors, setServerErrors] = useState({})
  const [placedOrderId, setPlacedOrderId] = useState(null)
  useDocumentTitle('Оформление заказа')
  async function placeOrder(customer) {
    if (isSubmitting) return
    setIsSubmitting(true)
    setSubmitError(null)
    setServerErrors({})
    try {
      const order = await createOrder({ ...customer, items: lines.map(line => ({ variant_id: line.variantId, quantity: line.quantity })) })
      setPlacedOrderId(order.id)
      clearCart()
      retry()
    } catch (error) {
      const data = error.data ?? {}
      const known = ['full_name', 'phone', 'address', 'delivery_zone', 'assembly_required', 'promo_code', 'comment']
      setServerErrors(data)
      const extra = Object.keys(data).filter(key => !known.includes(key))
      setSubmitError(extra.length || !Object.keys(data).length ? error.message : null)
      setIsSubmitting(false)
    }
  }
  if (placedOrderId !== null) return <Navigate to={`/orders/${placedOrderId}`} replace state={{ justPlaced: true }} />
  if (status !== 'success') return <CatalogStatus />
  if (!lines.length || unavailable.length) return <Navigate to="/cart" replace />
  return <div className="narrow"><CheckoutForm total={total} isSubmitting={isSubmitting} submitError={submitError} serverErrors={serverErrors} onSubmit={placeOrder} onCancel={() => navigate('/cart')} /></div>
}
export default CheckoutPage
