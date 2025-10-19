export function extractLocalTenDigits(input: string): string {
  let digits = (input || '').replace(/\D+/g, '')
  if (!digits) return ''
  // Снимаем ведущую 7/8, если пользователь вводит 11 цифр российский формат
  if (digits.length >= 1 && /^[78]/.test(digits)) {
    digits = digits.slice(1)
  }
  // Ограничиваем максимум 10 локальных цифр (### ###-##-##)
  if (digits.length > 10) digits = digits.slice(0, 10)
  return digits
}

export function normalizePhone(input: string): string {
  const local = extractLocalTenDigits(input)
  return `+7${local}`
}

export function formatPhoneDisplay(input: string): string {
  const local = extractLocalTenDigits(input)
  const a = local.slice(0, 3)
  const b = local.slice(3, 6)
  const c = local.slice(6, 8)
  const d = local.slice(8, 10)

  let res = '+7'
  if (a) res += ` (${a}`
  if (a && a.length === 3) res += ')'
  if (b) res += ` ${b}`
  if (c) res += `-${c}`
  if (d) res += `-${d}`
  return res
}


