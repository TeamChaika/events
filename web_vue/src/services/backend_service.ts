const envBase = (import.meta.env.VITE_API_BASE as string | undefined)
const API_BASE = envBase
  ?? ((typeof window !== 'undefined' && (location.hostname === 'localhost' || location.hostname === '127.0.0.1'))
      ? 'http://localhost:8000'
      : 'https://italy.chaika.team/api/v1')

export async function createQrPayment({
  sum,
  payment_purpose,
  meta,
  notification_url,
}: {
  sum: number
  payment_purpose: string
  meta?: Record<string, unknown>
  notification_url?: string
}) {
  const base = API_BASE.replace(/\/$/, '')
  const r = await fetch(`${base}/qr/create`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ sum, qr_size: 600, payment_purpose, meta, notification_url }),
  })
  if (!r.ok) throw new Error(await r.text())
  return r.json() as Promise<{ operation_id: string; qr_link: string; qr_img: string }>
}

export function getApiBase(): string { return API_BASE }


