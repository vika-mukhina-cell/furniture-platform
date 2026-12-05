export const PAGE_SIZE = 4

export const defaultFilters = {
  query: '',
  category: '',
  onlyInStock: false,
  sort: 'default',
}

export function filtersFromSearchParams(searchParams) {
  return {
    query: searchParams.get('q') ?? '',
    category: searchParams.get('category') ?? '',
    onlyInStock: searchParams.get('stock') === '1',
    sort: searchParams.get('sort') ?? 'default',
  }
}

export function filtersToSearchParams(filters) {
  const params = {}
  if (filters.query !== '') {
    params.q = filters.query
  }
  if (filters.category !== '') {
    params.category = filters.category
  }
  if (filters.onlyInStock) {
    params.stock = '1'
  }
  if (filters.sort !== 'default') {
    params.sort = filters.sort
  }
  return params
}

export function parsePage(value) {
  const page = Number.parseInt(value ?? '', 10)
  return Number.isInteger(page) && page >= 1 ? page : 1
}

export function filterProducts(products, filters) {
  const query = filters.query.trim().toLowerCase()

  return products.filter(
    (product) =>
      product.title.toLowerCase().includes(query) &&
      (filters.category === '' || product.category === filters.category) &&
      (!filters.onlyInStock || product.stock > 0),
  )
}

export function sortProducts(products, sort) {
  if (sort === 'price-asc') {
    return products.toSorted((a, b) => a.price - b.price)
  }
  if (sort === 'price-desc') {
    return products.toSorted((a, b) => b.price - a.price)
  }
  if (sort === 'title') {
    return products.toSorted((a, b) => a.title.localeCompare(b.title, 'ru'))
  }
  return products
}