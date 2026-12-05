import { lazy, Suspense } from 'react'
import ErrorBoundary from './components/ErrorBoundary.jsx'

import RequireStaff from './components/RequireStaff.jsx'
import StaffLayout from './pages/staff/StaffLayout.jsx'

import ForbiddenPage from './pages/ForbiddenPage.jsx'
import ProfilePage from './pages/ProfilePage.jsx'

import { Route, Routes } from 'react-router'
import Layout from './components/Layout.jsx'
import RequireAuth from './components/RequireAuth.jsx'
import CatalogPage from './pages/CatalogPage.jsx'
import ProductPage from './pages/ProductPage.jsx'
import CartPage from './pages/CartPage.jsx'

import LoginPage from './pages/LoginPage.jsx'
import RegisterPage from './pages/RegisterPage.jsx'

import NotFoundPage from './pages/NotFoundPage.jsx'
import './App.css'

const StaffHome = lazy(() => import('./pages/staff/StaffHome.jsx'))
const StaffOrders = lazy(() => import('./pages/staff/StaffOrders.jsx'))
const StaffProducts = lazy(() => import('./pages/staff/StaffProducts.jsx'))
const StaffProductEdit = lazy(() => import('./pages/staff/StaffProductEdit.jsx'))
const StaffPromos = lazy(() => import('./pages/staff/StaffPromos.jsx'))
const CheckoutPage = lazy(() => import('./pages/CheckoutPage.jsx'))
const OrderPage = lazy(() => import('./pages/OrderPage.jsx'))
const MyOrdersPage = lazy(() => import('./pages/MyOrdersPage.jsx'))

function App() {
  return (
    <ErrorBoundary><Suspense fallback={<p className="empty">Загрузка страницы…</p>}><Routes>
      <Route element={<RequireStaff />}>
        <Route path="staff" element={<StaffLayout />}>
          <Route index element={<StaffHome />} />
          <Route path="orders" element={<StaffOrders />} />
          <Route path="products" element={<StaffProducts />} />
          <Route path="products/new" element={<StaffProductEdit />} />
          <Route path="products/:productId/edit" element={<StaffProductEdit />} />
          <Route path="promos" element={<StaffPromos />} />
        </Route>
      </Route>
      <Route element={<Layout />}>
        <Route path="forbidden" element={<ForbiddenPage />} />
        <Route index element={<CatalogPage />} />
        <Route path="products/:productId" element={<ProductPage />} />
        <Route path="cart" element={<CartPage />} />
        <Route path="login" element={<LoginPage />} />
        <Route path="register" element={<RegisterPage />} />
        <Route element={<RequireAuth />}>
          <Route path="profile" element={<ProfilePage />} />
          <Route path="checkout" element={<CheckoutPage />} />
          <Route path="orders" element={<MyOrdersPage />} />
          <Route path="orders/:orderId" element={<OrderPage />} />
        </Route>
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes></Suspense></ErrorBoundary>
  )
}

export default App
