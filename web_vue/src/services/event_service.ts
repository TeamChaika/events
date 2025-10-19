import { supabase } from '@/app/supabase'

export type EventRow = {
  id: number
  created_at: string
  name: string | null
  price: number | null
  img_background: string | null
  img_logo: string | null
  description: string | null
  id_org: string | null
  date: string | null
  time: string | null // Postgres time comes as 'HH:mm:ss'
  sale_on: boolean | null
  img_card: string | null
}

export async function getEvents(): Promise<EventRow[]> {
  const { data, error } = await supabase.from('event').select('*').order('date', { ascending: true })
  if (error) throw error
  return (data ?? []) as EventRow[]
}

export async function getEventById(id: number): Promise<EventRow | null> {
  const { data, error } = await supabase.from('event').select('*').eq('id', id).single()
  if (error) throw error
  return data as EventRow
}


