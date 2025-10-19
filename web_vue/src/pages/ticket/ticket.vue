<template>
  <main class="min-h-screen text-white flex items-center justify-center p-6">
    <section class="w-full max-w-5xl print:max-w-full">
      <div v-if="loading" class="card p-6 animate-pulse">
        <div class="h-7 w-56 bg-white/10 rounded mb-4"></div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div class="space-y-3">
            <div class="h-5 w-40 bg-white/10 rounded"></div>
            <div class="h-5 w-56 bg-white/10 rounded"></div>
            <div class="h-5 w-48 bg-white/10 rounded"></div>
            <div class="h-5 w-32 bg-white/10 rounded"></div>
          </div>
          <div class="h-64 bg-white/10 rounded"></div>
        </div>
      </div>

      <div v-else-if="ticket" id="ticket-container" class="card p-6">
        <div class="flex items-center justify-between gap-4">
          <h1 class="text-xl font-montserrat">{{ cleanEventTitle(ticket.event) || 'Мероприятие' }}</h1>
          <span
            class="inline-flex items-center gap-2 px-3 py-1 rounded-full text-sm"
            :class="isPaid ? 'bg-green-400/10 text-green-300 border border-green-400/30' : 'bg-yellow-400/10 text-yellow-200 border border-yellow-400/30'"
          >
            <svg v-if="isPaid" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" class="w-4 h-4">
              <path fill-rule="evenodd" d="M2.25 12c0-5.385 4.365-9.75 9.75-9.75s9.75 4.365 9.75 9.75-4.365 9.75-9.75 9.75S2.25 17.385 2.25 12Zm13.36-1.814a.75.75 0 1 0-1.22-.872l-3.236 4.53-1.66-1.66a.75.75 0 1 0-1.06 1.061l2.25 2.25a.75.75 0 0 0 1.14-.094l3.446-4.215Z" clip-rule="evenodd"/>
            </svg>
            <svg v-else xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" class="w-4 h-4 animate-pulse">
              <path d="M12 2.25c-5.385 0-9.75 4.365-9.75 9.75s4.365 9.75 9.75 9.75 9.75-4.365 9.75-9.75S17.385 2.25 12 2.25Z"/>
            </svg>
            {{ isPaid ? 'Оплачен' : 'Ожидание оплаты' }}
          </span>
        </div>

        <div class="mt-6 grid grid-cols-1 md:grid-cols-2 gap-6">
          <!-- Детали -->
          <div class="space-y-3">
            <div class="bg-white/5 rounded p-3 border border-white/10">
              <div class="text-secondary-300 text-xs">Имя</div>
              <div class="text-base">{{ ticket.firtsname }} {{ ticket.lastname }}</div>
            </div>
            <div class="bg-white/5 rounded p-3 border border-white/10">
              <div class="text-secondary-300 text-xs">Телефон</div>
              <div class="text-base">{{ ticket.phone }}</div>
            </div>
            <div class="bg-white/5 rounded p-3 border border-white/10" v-if="eventDateTimeText">
              <div class="text-secondary-300 text-xs">Дата и время</div>
              <div class="text-base">{{ eventDateTimeText }}</div>
            </div>
            
            <div class="bg-white/5 rounded p-3 border border-white/10">
              <div class="text-secondary-300 text-xs">Гостей</div>
              <div class="text-base">{{ ticket.len || 1 }}</div>
            </div>
            <div class="bg-white/5 rounded p-3 border border-white/10">
              <div class="text-secondary-300 text-xs">Сумма</div>
              <div class="text-base">{{ formatPriceRub({ amount: ticket.price || 0 }) }}</div>
            </div>
          </div>

          <!-- QR -->
          <div class="flex flex-col items-center gap-3">
            <img v-if="qrDataUrl" :src="qrDataUrl" alt="QR" class="w-[280px] h-[280px] bg-white p-2 rounded" />
            <canvas v-else ref="canvas" width="280" height="280" class="w-[280px] h-[280px] bg-white p-2 rounded"></canvas>
            <div class="text-secondary-400 text-xs">Покажите QR на входе</div>
          </div>
        </div>

        <!-- Действия -->
        <div class="mt-6 flex flex-col sm:flex-row gap-3 no-print">
          <RouterLink class="btn-primary w-full sm:w-auto justify-center" :to="{ name: 'qrcode', params: { code: ticket.id } }">
            Открыть QR отдельно
          </RouterLink>
          <button @click="printTicket" class="btn-primary w-full sm:w-auto">Распечатать</button>
          <button v-if="canShare" @click="shareTicket" class="btn-primary w-full sm:w-auto">Поделиться</button>
        </div>
      </div>

      <div v-else class="text-center text-secondary-300">Загрузка...</div>
    </section>
  </main>
  </template>

<script setup lang="ts">
import { onMounted, ref, computed, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import { getTicketById } from '@/services/ticket_service'
import { getEventById, type EventRow } from '@/services/event_service'
import QRCode from 'qrcode'
import { formatPriceRub, formatDate } from '@/utils/format'
import { stripTrailingIdSuffix } from '@/utils/text'

const route = useRoute()
const ticket = ref<any>(null)
const qrLink = ref<string | null>(null)
const qrDataUrl = ref<string | null>(null)
const loading = ref(true)
const canvas = ref<HTMLCanvasElement | null>(null)
const canShare = computed(() => typeof navigator !== 'undefined' && !!navigator.share)
const isPaid = computed(() => {
  const s = ticket.value?.status
  if (s === 'paid') return true
  if (s === 5 || s === '5') return true
  return false
})
const eventInfo = ref<EventRow | null>(null)
const eventDateTimeText = computed(() => {
  if (!eventInfo.value) return ''
  const d = formatDate({ iso: eventInfo.value.date ?? '', pattern: 'd MMM y' })
  const t = formatDate({ iso: eventInfo.value.time ?? '', pattern: 'HH:mm' })
  return [d, t].filter(Boolean).join(' • ')
})

onMounted(async () => {
  const id = String(route.params.id)
  ticket.value = await getTicketById(id)
  // Загрузим дату/время события
  if (ticket.value?.id_event) {
    const evId = parseInt(String(ticket.value.id_event), 10)
    if (!Number.isNaN(evId)) {
      try { eventInfo.value = await getEventById(evId) } catch {}
    }
  }
  // Рисуем QR по id
  await nextTick()
  try {
    qrDataUrl.value = await QRCode.toDataURL(id, {
      width: 280,
      margin: 1,
      color: { dark: '#000000', light: '#FFFFFF' },
      errorCorrectionLevel: 'M',
    })
  } catch (e) {
    if (canvas.value) {
      try {
        await QRCode.toCanvas(canvas.value, id, {
          width: 280,
          margin: 1,
          color: { dark: '#000000', light: '#FFFFFF' },
        })
      } catch {}
    }
  }
  loading.value = false
})

function printTicket() {
  window.print()
}

async function shareTicket() {
  try {
    await navigator.share({ title: 'Билет', text: `${ticket.value?.event || 'Мероприятие'}`, url: window.location.href })
  } catch {}
}

function cleanEventTitle(title?: string) {
  return stripTrailingIdSuffix(title)
}
</script>

<style>
@media print {
  body { background: #fff; color: #000; }
  .no-print { display: none !important; }
  #ticket-container { box-shadow: none !important; border: 1px solid #ddd; }
}
</style>


