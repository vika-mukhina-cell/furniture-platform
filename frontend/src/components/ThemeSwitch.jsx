import { useEffect, useState } from 'react'
const KEY='furniture-theme-v1'
export default function ThemeSwitch(){
  const [theme,setTheme]=useState(()=>{try{return localStorage.getItem(KEY)||'system'}catch{return 'system'}})
  useEffect(()=>{const media=window.matchMedia('(prefers-color-scheme: dark)');const apply=()=>{document.documentElement.dataset.theme=theme==='system'?(media.matches?'dark':'light'):theme};apply();media.addEventListener('change',apply);return()=>media.removeEventListener('change',apply)},[theme])
  function change(e){setTheme(e.target.value);localStorage.setItem(KEY,e.target.value)}
  return <label className="theme-switch">Тема<select aria-label="Цветовая тема" value={theme} onChange={change}><option value="system">Системная</option><option value="light">Светлая</option><option value="dark">Тёмная</option></select></label>
}
