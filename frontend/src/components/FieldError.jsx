function messages(value) {
  if (Array.isArray(value)) return value.flatMap(messages)
  if (value && typeof value === 'object') return Object.values(value).flatMap(messages)
  return value == null ? [] : [String(value)]
}
function FieldError({ value }) {
  const list = messages(value)
  return list.length ? <span className="error" role="alert">{list.join(' ')}</span> : null
}
export default FieldError
