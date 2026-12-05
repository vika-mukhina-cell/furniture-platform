import { useEffect, useState } from 'react'
import { Link, useLocation, useParams } from 'react-router-dom'
import { fetchProduct } from '../api.js'
import VariantPicker from '../components/VariantPicker.jsx'
import ProductImage from '../components/ProductImage.jsx'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
import { rememberProduct } from '../utils/recentlyViewed.js'

function ProductPage() {
  const { productId } = useParams()
  const location = useLocation()
  const [result, setResult] = useState({ productId: null, product: null, error: null })
  useDocumentTitle(result.productId === productId && result.product ? result.product.title : 'Товар')
  useEffect(() => {
    let ignore = false
    fetchProduct(productId).then(product => {
      if (!ignore) {
        setResult({ productId, product, error: null })
        rememberProduct(product.id)
      }
    }).catch(error => {
      if (!ignore) setResult({ productId, product: null, error })
    })
    return () => { ignore = true }
  }, [productId])
  if (result.productId !== productId) return <p className="empty">Загрузка...</p>
  if (result.error) return <section className="details"><h2>{result.error.status === 404 ? 'Товар не найден' : 'Ошибка загрузки'}</h2><p>{result.error.message}</p><Link to="/">Вернуться в каталог</Link></section>
  const product = result.product
  const from = location.state?.from
  const catalogLink = typeof from === 'string' && from.startsWith('/') && !from.startsWith('//') ? from : '/'
  return (
    <section className="details">
      <Link to={catalogLink}>← Каталог</Link>
      <ProductImage product={product} className="product-image" />
      <p className="card-category">{product.category}</p>
      <h2>{product.title}</h2>
      <p>{product.description}</p>
      <VariantPicker key={product.id} product={product} />
      <p><Link to="/cart">Перейти в корзину</Link></p>
    </section>
  )
}
export default ProductPage
