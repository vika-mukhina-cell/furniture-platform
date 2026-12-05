import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import Filters from '../components/Filters.jsx'
import ProductList from '../components/ProductList.jsx'
import CatalogStatus from '../components/CatalogStatus.jsx'
import { fetchProductPage, fetchCategories } from '../api.js'
import { useCatalog } from '../context/CatalogContext.js'
import { recentIds } from '../utils/furnitureRecent.js'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'

function CatalogPage() {
  const [params, setParams] = useSearchParams()
  const { products, status } = useCatalog()
  const query = params.get('q') ?? ''
  const category = params.get('category') ?? ''
  const onlyInStock = params.get('stock') === '1'
  const sort = params.get('sort') ?? 'default'
  const rawPage = Number(params.get('page') ?? '1')
  const page = Number.isSafeInteger(rawPage) && rawPage > 0 ? rawPage : 1
  const key = JSON.stringify([query, category, onlyInStock, sort, page])
  const [result, setResult] = useState({ key: '', data: null, error: null })
  const [categories, setCategories] = useState(null)
  const [categoryError, setCategoryError] = useState(null)
  const [attempt, setAttempt] = useState(0)
  const [recent] = useState(recentIds)
  useDocumentTitle('Каталог')
  useEffect(() => {
    let ignore = false
    fetchCategories().then(data => {
      if (!ignore) { setCategories(data.map(item => item.name)); setCategoryError(null) }
    }).catch(error => { if (!ignore) setCategoryError(error.message) })
    return () => { ignore = true }
  }, [attempt])
  useEffect(() => {
    let ignore = false
    const options = { search: query, category, stock: onlyInStock ? '1' : '', sort, page }
    fetchProductPage(options).then(data => {
      if (!ignore) setResult({ key, data, error: null })
    }).catch(error => {
      if (!ignore) setResult({ key, data: null, error })
    })
    return () => { ignore = true }
  }, [key, query, category, onlyInStock, sort, page, attempt, status])
  const invalidPage = result.key === key && result.error?.status === 404 && page !== 1
  useEffect(() => {
    if (invalidPage || (params.has('page') && String(page) !== params.get('page'))) {
      const next = new URLSearchParams(params)
      next.delete('page')
      setParams(next, { replace: true })
    }
  }, [invalidPage, params, page, setParams])
  function change(name, value) {
    const next = new URLSearchParams(params)
    const field = { query: 'q', onlyInStock: 'stock', category: 'category', sort: 'sort' }[name]
    if (!field) return
    if (value && value !== 'default') next.set(field, name === 'onlyInStock' ? '1' : String(value))
    else next.delete(field)
    next.delete('page')
    setParams(next, { replace: name === 'query' })
  }
  function pageTo(value) {
    const next = new URLSearchParams(params)
    if (value === 1) next.delete('page')
    else next.set('page', String(value))
    setParams(next)
  }
  function retry() {
    setResult({ key: '', data: null, error: null })
    setAttempt(value => value + 1)
  }
  const data = result.key === key ? result.data : null
  const error = result.key === key ? result.error : null
  const pages = Math.ceil((data?.count ?? 0) / 8)
  const viewed = recent.map(id => products.find(product => product.id === id)).filter(Boolean)
  if (status !== 'success') return <CatalogStatus />
  return <>
    <Filters filters={{ query, category, onlyInStock, sort }} categories={categories ?? []} onChange={change} onReset={() => setParams({})} />
    {categoryError && <p className="error">Категории: {categoryError} <button type="button" onClick={retry}>Повторить</button></p>}
    {viewed.length > 0 && <section className="details"><h2>Вы смотрели</h2><div className="cart-actions">{viewed.map(product => <Link key={product.id} to={`/products/${product.id}`}>{product.title}</Link>)}</div></section>}
    {invalidPage ? <p>Переходим на первую страницу...</p> : error ? <p className="error" role="alert">{error.message} <button type="button" onClick={retry}>Повторить</button></p> : data === null ? <div aria-busy="true" aria-label="Загрузка каталога" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: 12 }}>{Array.from({ length: 6 }, (_, index) => <article key={index} className="card" aria-hidden="true"><div className="card-image" /><p>Загрузка...</p></article>)}</div> : <>
      <p>Найдено товаров: {data.count}</p>
      <ProductList products={data.results} />
      {pages > 1 && <nav className="cart-actions" aria-label="Страницы каталога">
        <button type="button" disabled={page === 1} onClick={() => pageTo(page - 1)}>Назад</button>
        {Array.from({ length: pages }, (_, index) => index + 1).map(number => <button key={number} type="button" disabled={number === page} aria-current={number === page ? 'page' : undefined} onClick={() => pageTo(number)}>{number}</button>)}
        <button type="button" disabled={page === pages} onClick={() => pageTo(page + 1)}>Вперёд</button>
      </nav>}
    </>}
  </>
}
export default CatalogPage
