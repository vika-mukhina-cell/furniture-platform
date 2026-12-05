import { Link } from 'react-router'
import { staffProducts } from '../../api.js'
import { useResource } from '../../hooks/useResource.js'
import { useDocumentTitle } from '../../hooks/useDocumentTitle.js'
export default function StaffProducts() {
  useDocumentTitle('Управление каталогом')
  const { data, error, loading, retry } = useResource(staffProducts)
  return <section className="staff-panel"><h1>Каталог</h1><p><Link className="staff-action" to="/staff/products/new">+ Добавить товар</Link></p>{loading && <p>Загрузка товаров…</p>}{error && <p className="error">{error.message} <button onClick={retry}>Повторить</button></p>}
    {data?.map(p => <article className="staff-tile staff-product" key={p.id}><img src={p.image || '/no-image.svg'} alt="" /><div><h2>{p.name}</h2><p>{p.is_active ? 'В каталоге' : 'Скрыт'} · Вариантов: {p.variants.length} · Остаток: {p.variants.reduce((n,v) => n + v.stock,0)}</p><Link to={`/staff/products/${p.id}/edit`}>Редактировать</Link></div></article>)}
  </section>
}
