const PROMO_CODES = {
  student10: 0.1,
}

function normalize(code) {
  return code.trim().toLowerCase()
}

export function isPromoValid(code) {
  return normalize(code) === '' || normalize(code) in PROMO_CODES
}

export function getDiscount(total, code) {
  const rate = PROMO_CODES[normalize(code)]
  return rate ? Math.round(total * rate) : 0
}