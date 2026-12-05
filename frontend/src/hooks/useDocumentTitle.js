import { useEffect } from 'react'
import { useCart } from '../context/CartContext.js'

export function useDocumentTitle(title) {
  const { count } = useCart()

  useEffect(() => {
    document.title = `${count > 0 ? `(${count}) ` : ''}${title} — ТехноМаркет`
  }, [title, count])
}