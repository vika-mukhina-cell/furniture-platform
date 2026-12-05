import { createContext, useContext } from 'react'

export const CatalogContext = createContext(null)

export function useCatalog() {
  const context = useContext(CatalogContext)
  if (context === null) {
    throw new Error('useCatalog можно вызывать только внутри CatalogProvider')
  }
  return context
}