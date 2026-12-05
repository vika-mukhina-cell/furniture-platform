import ThemeSwitch from './ThemeSwitch.jsx'
import { Link, NavLink } from 'react-router'
import { useAuth } from '../context/AuthContext.js'
import { useCart } from '../context/CartContext.js'
import { useCatalog } from '../context/CatalogContext.js'
import { formatPrice } from '../utils/format.js'

function Header() {
  const { count, total } = useCart()
  const { user, logout } = useAuth()
  const { products, status } = useCatalog()

  return (
    <header className="header">
      <Link to="/" className="brand">МебельМаркет</Link>
      {status === 'success' && (
        <p>Товаров в каталоге: {products.length}, в наличии: {products.filter((product) => product.stock > 0).length}</p>
      )}
      <nav className="nav">
        <NavLink to="/" end>Каталог</NavLink>
        <NavLink to="/cart">{count > 0 ? `Корзина: ${count} шт. на ${formatPrice(total)}` : 'Корзина'}</NavLink>
        {user ? (
          <>
            <NavLink to="/orders">Мои заказы</NavLink>
            <NavLink to="/profile">Профиль</NavLink>
            {(user.is_manager || user.role === 'manager' || user.role === 'admin') && (
              <NavLink to="/staff">Рабочее место</NavLink>
            )}
            <span className="nav-user">{user.username}</span>
            <button type="button" className="nav-logout" onClick={logout}>Выйти</button>
          </>
        ) : (
          <NavLink to="/login">Войти</NavLink>
        )}
      <ThemeSwitch /></nav>
    </header>
  )
}

export default Header
