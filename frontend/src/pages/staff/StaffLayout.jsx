import ThemeSwitch from '../../components/ThemeSwitch.jsx'
import { Link, NavLink, Outlet } from 'react-router'
import { useAuth } from '../../context/AuthContext.js'

export default function StaffLayout() {
  const { user, logout } = useAuth()
  return (
    <>
      <header className="header">
        <Link className="brand" to="/staff">МебельМаркет — рабочее место</Link>
        <nav className="nav">
          <NavLink to="/staff" end>Главная</NavLink>
          <NavLink to="/staff/orders">Заказы</NavLink>
          <NavLink to="/staff/products">Каталог</NavLink>
          <NavLink to="/staff/promos">Промокоды</NavLink>
          <Link to="/">Витрина</Link>
          <span>{user.username}</span>
          <button type="button" className="nav-logout" onClick={logout}>Выйти</button>
        <ThemeSwitch /></nav>
      </header>
      <main className="container"><Outlet /></main>
    </>
  )
}
