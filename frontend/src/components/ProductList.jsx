import ProductCard from './ProductCard.jsx'

function ProductList({ products, onReset }) {
  if (products.length === 0) {
    return (
      <div className="empty">
        <p>Ничего не найдено. Измените условия поиска.</p>
        <button type="button" className="secondary" onClick={onReset}>
          Сбросить фильтры
        </button>
      </div>
    )
  }

  return (
    <section className="product-list">
      {products.map((product) => (
        <ProductCard key={product.id} product={product} />
      ))}
    </section>
  )
}

export default ProductList