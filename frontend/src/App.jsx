import RequireStaff from './components/RequireStaff.jsx'
import StaffLayout from './pages/staff/StaffLayout.jsx'
import StaffPlaceholder from './pages/staff/StaffPlaceholder.jsx'
import ForbiddenPage from './pages/ForbiddenPage.jsx'
import ProfilePage from './pages/ProfilePage.jsx'
import MyOrdersPage from './pages/MyOrdersPage.jsx'
import { Route, Routes } from 'react-router-dom'
import Layout from './components/Layout.jsx'
import RequireAuth from './components/RequireAuth.jsx'
import CatalogPage from './pages/CatalogPage.jsx'
import ProductPage from './pages/ProductPage.jsx'
import CartPage from './pages/CartPage.jsx'
import CheckoutPage from './pages/CheckoutPage.jsx'
import LoginPage from './pages/LoginPage.jsx'
import RegisterPage from './pages/RegisterPage.jsx'
import OrderPage from './pages/OrderPage.jsx'
import NotFoundPage from './pages/NotFoundPage.jsx'
import './App.css'

function App() {
  return (
    <Routes>
      <Route element={<RequireStaff />}>
        <Route path="staff" element={<StaffLayout />}>
          <Route index element={<StaffPlaceholder title="Рабочее место менеджера" />} />
          <Route path="orders" element={<StaffPlaceholder title="Управление заказами" />} />
          <Route path="products" element={<StaffPlaceholder title="Управление каталогом" />} />
          <Route path="products/new" element={<StaffPlaceholder title="Добавление товара" />} />
          <Route path="products/:productId/edit" element={<StaffPlaceholder title="Редактирование товара" />} />
          <Route path="promos" element={<StaffPlaceholder title="Управление промокодами" />} />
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
    </Routes>
  )
}

export default App
