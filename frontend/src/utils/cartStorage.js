const KEY = 'furniture-variant-cart-v1'
export function loadCart() {
  try {
    const data = JSON.parse(localStorage.getItem(KEY) ?? '[]')
    return Array.isArray(data) ? data.filter(row => Number.isInteger(row.variantId) && Number.isInteger(row.quantity) && row.quantity > 0) : []
  } catch { return [] }
}
export function saveCart(items) {
  localStorage.setItem(KEY, JSON.stringify(items))
}
