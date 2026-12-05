import { useEffect, useState } from 'react'
import { checkPromo } from '../api.js'
import { loadPromo, storePromo } from '../utils/promoStorage.js'
import { formatPrice } from '../utils/format.js'
export default function PromoBox({total}) {
  const [input,setInput]=useState(loadPromo); const [code,setCode]=useState(loadPromo); const [attempt,setAttempt]=useState(0); const [result,setResult]=useState(null)
  const key=JSON.stringify([code,total,attempt]); const current=result?.key===key?result:null
  useEffect(()=>{ if(!code)return;let ignore=false;checkPromo(code,total).then(data=>{if(!ignore)setResult({key,data})}).catch(error=>{if(!ignore)setResult({key,error})});return()=>{ignore=true} },[key,code,total])
  function apply(e){e.preventDefault();const next=input.trim().toUpperCase();if(!next)return;storePromo(next);setCode(next);setAttempt(n=>n+1)}
  function clear(){storePromo('');setCode('');setInput('')}
  return <section className="staff-tile"><h2>Промокод</h2><form onSubmit={apply}><label>Код скидки<input value={input} onChange={e=>setInput(e.target.value)} maxLength={50}/></label><button disabled={!input.trim() || Boolean(code&&!current)}>Применить</button>{code&&<button type="button" onClick={clear}>Убрать</button>}</form>{code&&!current&&<p>Проверяем {code}…</p>}{code&&current?.error&&<p className="error" role="alert">{code}: {current.error.message}</p>}{code&&current?.data&&<p className="success">{code}: скидка {formatPrice(current.data.discount_amount)}. Товары со скидкой: {formatPrice(total-Number(current.data.discount_amount))}</p>}<p>Скидка пересчитывается при изменении корзины. Окончательная сумма определяется сервером при заказе.</p></section>
}
