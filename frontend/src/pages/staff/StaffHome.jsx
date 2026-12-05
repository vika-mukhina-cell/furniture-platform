import { Link } from 'react-router'
import { useDocumentTitle } from '../../hooks/useDocumentTitle.js'
export default function StaffHome() {
  useDocumentTitle('Рабочее место')
  return <section className="staff-panel"><h1>Рабочее место менеджера</h1><div className="staff-grid"><Link className="staff-tile" to="/staff/orders"><h2>Заказы</h2>Обработка заказов и доставка</Link><Link className="staff-tile" to="/staff/products"><h2>Каталог</h2>Товары, комплектации и фотографии</Link><Link className="staff-tile" to="/staff/promos"><h2>Промокоды</h2>Скидки и лимиты использования</Link></div></section>
}
