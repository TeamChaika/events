import { supabase } from '@/app/supabase'

export type TicketRow = {
  id: string
  created_at: string
  len: number | null
  pay: string | null
  firtsname: string | null
  lastname: string | null
  status: string | null
  table: string | null
  phone: string | null
  comment: string | null
  inhall: number | null
  smsrequest: string | null
  promo: string | null
  event: string | null
  id_event: string | null
  price: number | null
}

export async function getTicketById(id: string): Promise<TicketRow> {
  const { data, error } = await supabase.from('tickets').select('*').eq('id', id).single()
  if (error) throw error
  return data as TicketRow
}

export async function createTicket({
  len, firtsname, lastname, phone, promo, event, id_event, price,
  pay, status, table, comment, inhall, smsrequest,
}: Partial<TicketRow> & { firtsname: string, lastname: string, phone: string, event: string, id_event: string, price: number }) {
  const insert = {
    len: len ?? 1,
    firtsname,
    lastname,
    phone,
    promo: promo ?? null,
    event,
    id_event,
    price,
    pay: pay ?? null,
    status: status ?? 'new',
    table: table ?? null,
    comment: comment ?? null,
    inhall: inhall ?? null,
    smsrequest: smsrequest ?? null,
  }
  const { data, error } = await supabase.from('tickets').insert(insert).select().single()
  if (error) throw error
  return data as TicketRow
}


