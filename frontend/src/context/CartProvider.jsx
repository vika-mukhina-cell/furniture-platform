import { useEffect, useState } from 'react'
import { loadCart, saveCart } from '../utils/cartStorage.js'
import { CartContext } from './CartContext.js'
import { storePromo } from '../utils/promoStorage.js'
import { useCatalog } from './CatalogContext.js'

function CartProvider({ children }) {
  const { products } = useCatalog()
  const [cartItems, setCartItems] = useState(loadCart)
  useEffect(() => { saveCart(cartItems) }, [cartItems])
  const variants = products.flatMap(product => (product.variants ?? []).map(variant => ({ product, variant })))
  const lines = cartItems.map(item => {
    const found = variants.find(row => row.variant.id === item.variantId)
    if (!found) return null
    return { ...item, productId: found.product.id, product: found.product, variant: found.variant }
  }).filter(Boolean)
  const unavailable = cartItems.filter(item => !lines.some(line => line.variantId === item.variantId))
  const count = lines.reduce((sum, line) => sum + line.quantity, 0)
  const total = lines.reduce((sum, line) => sum + Number(line.variant.price) * line.quantity, 0)
  function getVariantQuantity(id) {
    return cartItems.find(item => item.variantId === Number(id))?.quantity ?? 0
  }
  function getQuantity(productId) {
    return lines.filter(line => line.productId === Number(productId)).reduce((sum, line) => sum + line.quantity, 0)
  }
  function addVariantToCart(id) {
    const variantId = Number(id)
    const found = variants.find(row => row.variant.id === variantId)
    if (!found) return
    setCartItems(prev => {
      const existing = prev.find(item => item.variantId === variantId)
      const max = Math.min(99, found.variant.stock)
      if ((existing?.quantity ?? 0) >= max) return prev
      return existing ? prev.map(item => item.variantId === variantId ? { ...item, quantity: item.quantity + 1 } : item) : [...prev, { variantId, quantity: 1 }]
    })
  }
  function addToCart(productId) {
    const found = variants.find(row => row.product.id === Number(productId) && row.variant.stock > getVariantQuantity(row.variant.id))
    if (found) addVariantToCart(found.variant.id)
  }
  function changeQuantity(id, delta) {
    const variantId = Number(id)
    const found = variants.find(row => row.variant.id === variantId)
    setCartItems(prev => prev.map(item => {
      if (item.variantId !== variantId) return item
      const next = item.quantity + delta
      return { ...item, quantity: delta > 0 ? Math.max(item.quantity, Math.min(next, 99, found?.variant.stock ?? 0)) : Math.max(0, next) }
    }).filter(item => item.quantity > 0))
  }
  function setQuantity(id, quantity) {
    const variantId = Number(id)
    const found = variants.find(row => row.variant.id === variantId)
    const next = Math.trunc(Number(quantity))
    if (!Number.isFinite(next)) return
    setCartItems(prev => prev.map(item => item.variantId === variantId ? { ...item, quantity: Math.max(0, Math.min(next, 99, found?.variant.stock ?? 0)) } : item).filter(item => item.quantity > 0))
  }
  function removeFromCart(id) {
    setCartItems(prev => prev.filter(item => item.variantId !== Number(id)))
  }
  function clearCart() { setCartItems([]); storePromo('') }
  const value = { lines, unavailable, count, total, getQuantity, getVariantQuantity, addToCart, addVariantToCart, changeQuantity, setQuantity, removeFromCart, clearCart }
  return <CartContext.Provider value={value}>{children}</CartContext.Provider>
}
export default CartProvider
