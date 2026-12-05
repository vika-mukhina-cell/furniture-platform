function ProductImage({ product, className }) {
  return <img className={className} src={product.image || '/no-image.svg'} alt={product.title} onError={event => {
    const image = event.currentTarget
    if (!image.src.endsWith('/no-image.svg')) image.src = '/no-image.svg'
  }} />
}
export default ProductImage
