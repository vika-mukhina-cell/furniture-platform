import { Link } from 'react-router-dom'
import { useCart } from '../context/CartContext.js'
import { formatPrice } from '../utils/format.js'

function Cart({ lines, total, onChangeQuantity, onRemove, onClear, onCheckout }) {
  const { setQuantity, unavailable } = useCart()
  return (
    <section className="details">
      <h2>Корзина</h2>
      {unavailable.map(item => <p key={item.variantId} className="error">Вариант #{item.variantId} недоступен. <button type="button" onClick={() => onRemove(item.variantId)}>Удалить</button></p>)}
      {!lines.length && <p>Корзина пуста. <Link to="/">В каталог</Link></p>}
      {lines.map(line => (
        <div className="furniture-cart-line" key={line.variantId}>
          <div><Link to={`/products/${line.productId}`}>{line.product.title}</Link><p>{line.variant.material}, {line.variant.color}</p><p>{formatPrice(line.variant.price)} / шт.</p></div>
          <div className="cart-actions">
            <button type="button" onClick={() => onChangeQuantity(line.variantId, -1)}>-</button>
            <input aria-label="Количество" type="number" min="1" max={Math.min(99, line.variant.stock)} value={line.quantity} onChange={event => { if (event.target.value) setQuantity(line.variantId, event.target.value) }} />
            <button type="button" disabled={line.quantity >= Math.min(99, line.variant.stock)} onClick={() => onChangeQuantity(line.variantId, 1)}>+</button>
            <button type="button" onClick={() => onRemove(line.variantId)}>Удалить</button>
          </div>
          <b>{formatPrice(Number(line.variant.price) * line.quantity)}</b>
          {line.quantity > line.variant.stock && <p className="error">Остаток изменился: {line.variant.stock} шт.</p>}
        </div>
      ))}
      <p className="cart-total">Итого: {formatPrice(total)}</p>
      <div className="cart-actions"><button type="button" onClick={onClear} disabled={!lines.length && !unavailable.length}>Очистить корзину</button><button type="button" disabled={!lines.length || unavailable.length > 0} onClick={onCheckout}>Оформить заказ</button></div>
    </section>
  )
}
export default Cart
