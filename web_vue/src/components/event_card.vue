<template>
  <div class="w-[370px] h-[190px] rounded-xl overflow-hidden relative card card-hover">
    <img v-if="bgimg" :src="bgimg" class="absolute inset-0 w-full h-full object-cover" />
    <div class="absolute inset-0 bg-gradient-to-b from-black/10 to-black/0" />
    <div class="relative p-5 h-full flex flex-col justify-between">
      <div class="text-white">
        <h3 class="text-2xl font-montserrat font-semibold drop-shadow">
          {{ valueOrDefault({ value: event, fallback: 'Мероприятие' }) }}
        </h3>
        <div class="text-xl text-white/90">
          {{ formatPriceRub({ amount: price ?? 1000 }) }}
        </div>
      </div>
      <div class="text-white/90 text-sm text-right">
        <template v-if="formatDate({ iso: date, pattern: 'd/M/y' })">
          {{ formatDate({ iso: date, pattern: 'd/M/y' }) }}
        </template>
        <template v-if="formatDate({ iso: time, pattern: 'HH:mm' })">
          {{ ' ' + formatDate({ iso: time, pattern: 'HH:mm' }) }}
        </template>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { formatDate, formatPriceRub, valueOrDefault } from '@/utils/format'

defineProps<{
  price?: number
  event?: string
  date?: string | Date
  time?: string | Date
  bgimg?: string
}>()
</script>


