const RECENT_KEY = 'technomarket-recent'
const RECENT_LIMIT = 4

export function loadRecent() {
  try {
    const saved = localStorage.getItem(RECENT_KEY)
    const list = saved ? JSON.parse(saved) : []
    return Array.isArray(list) ? list : []
  } catch {
    return []
  }
}

export function rememberProduct(productId) {
  const next = [productId, ...loadRecent().filter((id) => id !== productId)].slice(
    0,
    RECENT_LIMIT,
  )
  localStorage.setItem(RECENT_KEY, JSON.stringify(next))
}