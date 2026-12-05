import { useEffect } from 'react'
import { Outlet, useLocation } from 'react-router-dom'
import Footer from './Footer.jsx'
import Header from './Header.jsx'

const CURRENT_YEAR = new Date().getFullYear()

function Layout() {
  const { pathname } = useLocation()

  useEffect(() => {
    window.scrollTo(0, 0)
  }, [pathname])

  return (
    <>
      <Header />
      <main className="page">
        <Outlet />
      </main>
      <Footer shopName="МебельМаркет" year={CURRENT_YEAR} />
    </>
  )
}

export default Layout
