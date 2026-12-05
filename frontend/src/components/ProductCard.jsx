import { Link, useLocation } from 'react-router-dom'
import VariantPicker from './VariantPicker.jsx'
import ProductImage from './ProductImage.jsx'

function ProductCard({ product }) {
  const location = useLocation()
  return (
    <article className="card">
      <ProductImage product={product} className="card-image" />
      <span className="card-category">{product.category}</span>
      <h2><Link to={`/products/${product.id}`} state={{ from: location.pathname + location.search }} className="title-link">{product.title}</Link></h2>
      <VariantPicker product={product} />
    </article>
  )
}
export default ProductCard
