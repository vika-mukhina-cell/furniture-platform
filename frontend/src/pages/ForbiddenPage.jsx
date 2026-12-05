import { Link } from 'react-router-dom'

export default function ForbiddenPage() {
  return <section className="details narrow"><h2>Нет доступа</h2><p>Раздел доступен сотрудникам магазина.</p><Link to="/">На главную</Link></section>
}
