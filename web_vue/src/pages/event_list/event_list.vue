<template>
  <main class="min-h-screen text-white">
    <section class="container mx-auto p-6">
      <h1 class="text-3xl font-montserrat mb-6">События</h1>
      <div class="grid gap-6 sm:grid-cols-2 xl:grid-cols-3">
        <RouterLink v-for="ev in events" :key="ev.id" :to="{ name: 'event', params: { id: ev.id } }" class="block">
          <EventCard :event="ev.name ?? undefined" :price="ev.price ?? undefined" :date="ev.date ?? undefined" :time="ev.time ?? undefined" :bgimg="ev.img_card ?? ev.img_background ?? undefined" />
        </RouterLink>
      </div>
    </section>
  </main>
  </template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { getEvents, type EventRow } from '@/services/event_service'
import EventCard from '@/components/event_card.vue'

const events = ref<EventRow[]>([])

onMounted(async () => {
  events.value = await getEvents()
})
</script>


