<template>
  <main class="min-h-screen flex items-center justify-center">
    <section class="container mx-auto p-6 max-w-2xl w-full">
      <div class="card p-6 relative">
        <h1 class="text-3xl font-montserrat mb-4">{{ event?.name }}</h1>

        <div class="space-y-2">
          <label class="block text-sm text-secondary-300">Имя</label>
          <input v-model="firstName" class="input" placeholder="Иван" :disabled="isSubmitting" />
        </div>

        <div class="space-y-2">
          <label class="block text-sm text-secondary-300">Фамилия</label>
          <input v-model="lastName" class="input" placeholder="Иванов" :disabled="isSubmitting" />
        </div>

        <div class="space-y-2">
          <label class="block text-sm text-secondary-300">Телефон</label>
          <input
            :value="formatPhoneDisplay(phoneNumber)"
            @input="handlePhoneInput"
            inputmode="tel"
            autocomplete="tel"
            maxlength="18"
            class="input"
            :disabled="isSubmitting"
            placeholder="Например: +7 (999) 123-45-67"
          />
        </div>

        <div class="space-y-2">
          <label class="block text-sm text-secondary-300">Количество гостей</label>
          <input type="number" min="1" v-model.number="adult" class="input" :disabled="isSubmitting" />
        </div>

        <div class="grid grid-cols-2 gap-3 items-center mt-4">
          <div class="text-xl">Итого: {{ formatPriceRub({ amount: totalPrice }) }}</div>
          <button @click="reserve" class="btn-primary w-full flex items-center justify-center gap-2" :class="{ 'opacity-60 cursor-not-allowed': isSubmitting }" :disabled="isSubmitting">
            <span v-if="isSubmitting" class="w-4 h-4 border-2 border-primary-200 border-t-transparent rounded-full animate-spin"></span>
            <span>{{ isSubmitting ? 'Создание QR...' : 'Оплатить' }}</span>
          </button>
        </div>

        <div v-if="isSubmitting" class="absolute inset-0 rounded-xl bg-black/40 grid place-items-center">
          <div class="w-10 h-10 border-2 border-primary-500 border-t-transparent rounded-full animate-spin"></div>
        </div>
      </div>
    </section>
  </main>
</template>

<script setup lang="ts">
import { onMounted, ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getEventById, type EventRow } from '@/services/event_service'
import { createReservation } from '@/services/reservation_service'
import { createQrPayment } from '@/services/backend_service'
import { formatPriceRub } from '@/utils/format'
import { formatPhoneDisplay, normalizePhone } from '@/utils/phone'

const route = useRoute()
const router = useRouter()

const event = ref<EventRow | null>(null)
const firstName = ref('')
const lastName = ref('')
const phoneNumber = ref('')
const email = ref('')
const adult = ref(1)
const children = ref(0)

const basePrice = computed(() => (event?.value?.price ?? 0) * (adult.value || 1))
const totalPrice = computed(() => basePrice.value)
const isSubmitting = ref(false)

onMounted(async () => {
  const id = Number(route.params.id)
  event.value = await getEventById(id)
})


async function reserve() {
  if (!firstName.value || !lastName.value || !phoneNumber.value) { promoError.value = 'Укажите имя, фамилию и телефон'; return }
  const dateReserve = event.value?.date ?? new Date().toISOString().slice(0, 10)
  const timeReserve = (event.value?.time && /^\d{2}:\d{2}/.test(event.value.time)) ? event.value.time : '18:00:00'
  isSubmitting.value = true
  const reservation = await createReservation({
    firstName: firstName.value,
    lastName: lastName.value,
    phoneNumber: normalizePhone(phoneNumber.value),
    email: email.value || 'noreply@example.com',
    adult: adult.value,
    children: children.value,
    dateReserve,
    timeReserve,
    location: 'hall',
    mr: 'mr',
    message: undefined,
    // promoCode убран
  })
  const sum = (event.value?.price ?? 0) * (adult.value || 1)
  const payment_purpose = `Оплата билета на вечеринку ${event.value?.name}. Имя: ${firstName.value} ${lastName.value}, Телефон: ${phoneNumber.value}`
  try {
    const { operation_id, qr_img, qr_link } = await createQrPayment({
      sum,
      payment_purpose,
      meta: {
        firstname: firstName.value,
        lastname: lastName.value,
        phone: normalizePhone(phoneNumber.value),
        event_name: event.value?.name,
        event_id: String(event.value?.id),
        price: event.value?.price ?? 0,
        len: adult.value,
      },
    })
    router.push({ name: 'qrcode', params: { code: operation_id }, query: { img: qr_img, link: qr_link } })
  } finally {
    isSubmitting.value = false
  }
}

function handlePhoneInput(e: Event) {
  const el = e.target as HTMLInputElement
  const normalized = normalizePhone(el.value)
  phoneNumber.value = normalized
  el.value = formatPhoneDisplay(normalized)
}
</script>


