export function stripTrailingIdSuffix(input?: string | null): string {
  if (!input) return ''
  return String(input).replace(/\s*\(\d+\)\s*$/u, '').trim()
}


