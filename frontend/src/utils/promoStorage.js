const KEY = 'furniture-applied-promo-v1'
export function loadPromo() { try { return localStorage.getItem(KEY) ?? '' } catch { return '' } }
export function storePromo(code) { if (code) localStorage.setItem(KEY,code); else localStorage.removeItem(KEY) }
