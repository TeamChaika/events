import { supabase } from '@/app/supabase'

export async function applyPromocode({ code, eventId }: { code: string, eventId: number }) {
  const { data, error } = await supabase
    .from('promocode')
    .select('*')
    .eq('code', code)
    .eq('event_id', eventId)
    .maybeSingle()
  if (error) throw error
  return data
}


