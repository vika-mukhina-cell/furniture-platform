import { Link, useLocation } from 'react-router'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'

function NotFoundPage() {
  const { pathname } = useLocation()

  useDocumentTitle('Страница не найдена')

  return (
    <section className="details narrow">
      <h2>Страница не найдена</h2>
      <p>
        Адреса <code>{pathname}</code> в магазине нет.
      </p>
      <Link to="/">← На главную</Link>
    </section>
  )
}

export default NotFoundPage