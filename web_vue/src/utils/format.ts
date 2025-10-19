import { format, parseISO } from 'date-fns'
import { ru } from 'date-fns/locale'

export function formatDate({ iso, pattern }: { iso?: string | Date | null, pattern: string }) {
  if (!iso) return ''
  let date: Date
  if (typeof iso === 'string') {
    // поддержка 'HH:mm:ss' (Postgres TIME) и ISO даты
    if (/^\d{2}:\d{2}(:\d{2})?$/.test(iso)) {
      // привяжем к сегодняшней дате
      const [hh, mm, ss = '00'] = iso.split(':')
      const d = new Date()
      d.setHours(Number(hh), Number(mm), Number(ss), 0)
      date = d
    } else {
      const parsed = parseISO(iso)
      date = Number.isNaN(parsed.getTime()) ? new Date(iso) : parsed
    }
  } else {
    date = iso as Date
  }
  if (Number.isNaN(date?.getTime?.())) return ''
  try {
    return format(date as Date, pattern, { locale: ru })
  } catch {
    return ''
  }
}

export function formatPriceRub({ amount }: { amount: number }) {
  return new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB', maximumFractionDigits: 0 }).format(amount)
}

export function valueOrDefault<T>({ value, fallback }: { value: T | null | undefined, fallback: T }): T {
  if (value === undefined || value === null) return fallback
  return value
}


