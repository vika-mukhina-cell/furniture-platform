import { clearTokens, getAccessToken, getRefreshToken, saveTokens } from './utils/tokenStorage.js'

const API_URL = import.meta.env.VITE_API_URL ?? ''
const UNAVAILABLE = 'Сервер недоступен. Проверьте, что запущен Django: python manage.py runserver'
let onUnauthorized = () => {}
let refreshPromise = null
let refreshingToken = null

export function setUnauthorizedHandler(handler) {
  onUnauthorized = handler
}

async function send(path, { method = 'GET', body, auth = true } = {}) {
  const headers = {}
  if (body !== undefined && !(body instanceof FormData)) headers['Content-Type'] = 'application/json'
  const token = getAccessToken()
  if (auth && token) headers.Authorization = `Bearer ${token}`
  let response
  try {
    response = await fetch(API_URL + path, {
      method,
      headers,
      body: body === undefined ? undefined : body instanceof FormData ? body : JSON.stringify(body),
    })
  } catch {
    throw new Error(UNAVAILABLE)
  }
  if (response.status === 502 || response.status === 503) throw new Error(UNAVAILABLE)
  return response
}

async function refreshAccessToken(refresh) {
  if (!refresh) return false
  if (!refreshPromise || refreshingToken !== refresh) {
    refreshingToken = refresh
    const pending = (async () => {
      const response = await send('/api/auth/token/refresh/', {
        method: 'POST', body: { refresh }, auth: false,
      })
      if (!response.ok) return false
      const tokens = await response.json()
      if (getRefreshToken() !== refresh) return false
      saveTokens(tokens)
      return true
    })()
    refreshPromise = pending
    const clearPending = () => {
      if (refreshPromise === pending) {
        refreshPromise = null
        refreshingToken = null
      }
    }
    pending.then(clearPending, clearPending)
  }
  return refreshPromise
}

function errorMessage(data) {
  if (typeof data?.detail === 'string') return data.detail
  return Object.entries(data ?? {})
    .map(([field, messages]) => `${field}: ${[].concat(messages).map((message) => typeof message === 'object' ? JSON.stringify(message) : message).join(' ')}`)
    .join('; ')
}

async function request(path, options = {}) {
  const oldAccess = getAccessToken()
  const oldRefresh = getRefreshToken()
  let response = await send(path, options)
  if (response.status === 401 && options.auth !== false && oldRefresh && getRefreshToken() === oldRefresh) {
    const currentAccess = getAccessToken()
    const refreshed = (currentAccess && currentAccess !== oldAccess) || await refreshAccessToken(oldRefresh)
    if (refreshed && getRefreshToken()) {
      response = await send(path, options)
    } else if (getRefreshToken() === oldRefresh) {
      clearTokens()
      onUnauthorized()
    }
  }
  if (!response.ok) {
    let data = {}
    let message = `Сервер ответил ошибкой ${response.status}`
    try {
      data = await response.json()
      message = errorMessage(data) || message
    } catch {
      // A proxy error may not contain JSON.
    }
    const error = new Error(message)
    error.status = response.status
    error.data = data
    throw error
  }
  return response.json()
}

export function fetchProductPage(params = {}) {
  const query = new URLSearchParams(params).toString()
  return request(`/api/catalog/products/${query ? `?${query}` : ''}`)
}

// Keep the full variant index for the existing cart, independently of the visible catalog page.
export async function fetchProducts() {
  const products = []
  let page = 1
  while (true) {
    const data = await fetchProductPage({ page })
    if (Array.isArray(data)) return data
    products.push(...data.results)
    if (!data.next) return products
    page += 1
  }
}

export function fetchCategories() {
  return request('/api/catalog/categories/')
}

export function fetchProduct(id) {
  return request(`/api/catalog/products/${id}/`)
}

export async function fetchProductsByCategory(category) {
  const products = await fetchProducts()
  return products.filter((product) => product.category === category)
}

export function login(username, password) {
  return request('/api/auth/token/', { method: 'POST', body: { username, password }, auth: false })
}

export function register(data) {
  return request('/api/auth/register/', { method: 'POST', body: data, auth: false })
}

export function fetchMe() {
  return request('/api/auth/me/')
}

export function createOrder(order) {
  return request('/api/orders/', { method: 'POST', body: order })
}

export function fetchOrders() {
  return request('/api/orders/')
}

export function fetchOrder(id) {
  return request(`/api/orders/${id}/`)
}

export function fetchDeliveryZones() {
  return request('/api/delivery-zones/')
}

export function cancelOrder(id) {
  return request(`/api/orders/${id}/cancel/`, { method: 'POST' })
}

export function updateProfile(data) {
  return request('/api/auth/me/', { method: 'PATCH', body: data })
}

export function fetchMaterials() {
  return request('/api/catalog/materials/')
}

export function fetchColors() {
  return request('/api/catalog/colors/')
}

export function staffOrders(status = '') { return request(`/api/staff/orders/${status ? '?' + new URLSearchParams({ status }) : ''}`) }
export function staffOrderStatus(id, status) { return request(`/api/staff/orders/${id}/status/`, { method: 'PATCH', body: { status } }) }
export function staffProducts() { return request('/api/staff/products/') }
export function staffProduct(id) { return request(`/api/staff/products/${id}/`) }
export function saveStaffProduct(id, body) { return request(id ? `/api/staff/products/${id}/` : '/api/staff/products/', { method: id ? 'PATCH' : 'POST', body }) }
export function saveStaffVariant(productId, id, body) { return request(`/api/staff/products/${productId}/variants/${id ? id + '/' : ''}`, { method: id ? 'PATCH' : 'POST', body }) }

export function checkPromo(code, total) { return request('/api/promo/check/', { method: 'POST', body: { code, items_total: Number(total).toFixed(2) }, auth: false }) }
export function staffPromos() { return request('/api/staff/promos/') }
export function saveStaffPromo(id, body) { return request(id ? `/api/staff/promos/${id}/` : '/api/staff/promos/', { method: id ? 'PATCH' : 'POST', body }) }
