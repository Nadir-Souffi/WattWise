// Keep one bill per quarter (the most recently saved one), oldest to newest
export function uniqueQuarters(bills) {
  const byPeriod = new Map()
  bills.forEach((b) => {
    const key = `${b.year}-${b.quarter}`
    const existing = byPeriod.get(key)
    if (!existing || b.id > existing.id) byPeriod.set(key, b)
  })
  return [...byPeriod.values()].sort((a, b) => a.year - b.year || a.quarter - b.quarter)
}

export const periodLabel = (b) => `Q${b.quarter} ${b.year}`