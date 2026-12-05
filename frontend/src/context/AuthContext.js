import { createContext, useContext } from 'react'

export const AuthContext = createContext(null)

export function useAuth() {
  const context = useContext(AuthContext)
  if (context === null) throw new Error('useAuth необходимо вызывать внутри AuthProvider')
  return context
}
