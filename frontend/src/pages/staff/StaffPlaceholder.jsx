import { Link } from 'react-router-dom'

export default function StaffPlaceholder({ title }) {
  return (
    <section className="details narrow">
      <h2>{title}</h2>
      <p>Каркас контрольной точки 1. Рабочие операции будут подключены к API на следующих этапах.</p>
      <Link to="/staff">Рабочее место</Link>
    </section>
  )
}
