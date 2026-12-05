const KEY = 'furniture-recent-products-v1'
export function recentIds() {
  try {
    const ids = JSON.parse(localStorage.getItem(KEY) ?? '[]')
    return Array.isArray(ids) ? ids.slice(0, 4) : []
  } catch { return [] }
}
export function rememberProduct(id) {
  localStorage.setItem(KEY, JSON.stringify([id, ...recentIds().filter(value => value !== id)].slice(0, 4)))
}
