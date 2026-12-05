import { useEffect, useState } from 'react'
export function useResource(loader, key = '') {
  const [attempt, setAttempt] = useState(0)
  const [result, setResult] = useState(null)
  useEffect(() => {
    let ignore = false
    loader().then(data => { if (!ignore) setResult({ key, attempt, data }) }).catch(error => { if (!ignore) setResult({ key, attempt, error }) })
    return () => { ignore = true }
  }, [loader, key, attempt])
  const current = result?.key === key && result?.attempt === attempt ? result : null
  return { data: current?.data, error: current?.error, loading: current === null, retry: () => setAttempt(n => n + 1) }
}
