import { supabase } from '@/app/supabase'

// Схема reservations из Flutter: см. lib/backend/supabase/database/tables/reservations.dart
// Требуемые поля: adult, children, date_reserve, time_reserve, location, mr, first_name, last_name, email, phone_number

export async function createReservation({
  firstName, lastName, phoneNumber, email = 'noreply@example.com', adult = 1, children = 0,
  dateReserve, timeReserve, location = 'hall', mr = 'mr', message, promoCode,
}: {
  firstName: string
  lastName: string
  phoneNumber: string
  email?: string
  adult?: number
  children?: number
  dateReserve: string // ISO date
  timeReserve: string // 'HH:mm:ss'
  location?: string
  mr?: string
  message?: string
  promoCode?: string
}) {
  const payload = {
    adult,
    children,
    date_reserve: dateReserve,
    time_reserve: timeReserve,
    location,
    mr,
    first_name: firstName,
    last_name: lastName,
    email,
    phone_number: phoneNumber,
    message: message ?? null,
    promo_code: promoCode ?? null,
  }
  const { data, error } = await supabase.from('reservations').insert(payload).select().single()
  if (error) throw error
  return data
}


