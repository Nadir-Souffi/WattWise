export const CURRENCY = 'DZD'

export const formatNumber = (n, digits = 0) =>
  n.toLocaleString('fr-FR', { minimumFractionDigits: digits, maximumFractionDigits: digits })

export const formatDA = (n) => `${formatNumber(n, 2)} ${CURRENCY}`

// "2024-12-05" becomes "05/12/2024", done by hand to avoid time zone surprises
export const formatDate = (iso) => {
  if (!iso) return '—'
  const [y, m, d] = iso.split('-')
  return `${d}/${m}/${y}`
}

export const signed = (n) => `${n > 0 ? '+' : ''}${n}`