import { useState } from 'react'
import { useCart } from '../context/CartContext.js'
import { formatPrice } from '../utils/format.js'

function VariantPicker({ product }) {
  const { getVariantQuantity, addVariantToCart } = useCart()
  const variants = product.variants ?? []
  const [selectedId, setSelectedId] = useState(null)
  const variant = variants.find(item => item.id === selectedId) ?? variants.find(item => item.stock > 0) ?? variants[0]
  if (!variant) return <p className="card-stock out">Нет доступных вариантов</p>
  const inCart = getVariantQuantity(variant.id)
  const available = Math.max(0, variant.stock - inCart)
  const materials = [...new Set(variants.map(item => item.material_id))]
  const colors = variants.filter(item => item.material_id === variant.material_id)
  return (
    <div className="variant-picker">
      <label>Материал
        <select value={variant.material_id} onChange={event => {
          const materialId = Number(event.target.value)
          const options = variants.filter(item => item.material_id === materialId)
          setSelectedId((options.find(item => item.color === variant.color) ?? options.find(item => item.stock > 0) ?? options[0]).id)
        }}>
          {materials.map(id => <option key={id} value={id}>{variants.find(item => item.material_id === id).material}</option>)}
        </select>
      </label>
      <label>Цвет
        <select value={variant.id} onChange={event => setSelectedId(Number(event.target.value))}>
          {colors.map(item => <option key={item.id} value={item.id}>{item.color}</option>)}
        </select>
      </label>
      <p className="card-price">{formatPrice(variant.price)}</p>
      <p className={available > 0 ? 'card-stock' : 'card-stock out'}>{available > 0 ? `Осталось: ${available} шт.` : 'Нет в наличии для добавления'}</p>
      <button type="button" disabled={available <= 0 || inCart >= 99} onClick={() => addVariantToCart(variant.id)}>В корзину</button>
      {inCart > 0 && <p className="card-incart">В корзине: {inCart} шт.</p>}
    </div>
  )
}
export default VariantPicker
