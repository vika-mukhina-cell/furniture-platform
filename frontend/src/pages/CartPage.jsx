import PromoBox from '../components/PromoBox.jsx'
import { useNavigate } from 'react-router'
import Cart from '../components/Cart.jsx'
import CatalogStatus from '../components/CatalogStatus.jsx'
import { useCart } from '../context/CartContext.js'
import { useCatalog } from '../context/CatalogContext.js'
function CartPage() {
  const { lines, total, changeQuantity, removeFromCart, clearCart } = useCart()
  const { status } = useCatalog()
  const navigate = useNavigate()
  if (status !== 'success') return <CatalogStatus />
  return <div className="narrow">{lines.length > 0 && <PromoBox total={total} />}<Cart lines={lines} total={total} onChangeQuantity={changeQuantity} onRemove={removeFromCart} onClear={clearCart} onCheckout={() => navigate('/checkout')} /></div>
}
export default CartPage
