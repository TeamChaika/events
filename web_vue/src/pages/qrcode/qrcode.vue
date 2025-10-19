<template>
  <main class="min-h-screen flex items-center justify-center p-6">
    <div class="card p-6 flex flex-col items-center gap-4 w-[360px]">
      <img v-if="qrImg" :src="qrImg" alt="QR" class="w-64 h-64 object-contain bg-white p-2 rounded" />
      <canvas v-else ref="canvas" class="bg-white p-2 rounded" />
      <a
        v-if="qrLink"
        :href="qrLink"
        target="_blank"
        rel="noopener"
        class="btn-primary w-full justify-center gap-2"
      >
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" class="w-5 h-5">
          <path d="M5 12.75A.75.75 0 0 1 5.75 12h9.69l-3.72-3.72a.75.75 0 1 1 1.06-1.06l5 5a.75.75 0 0 1 0 1.06l-5 5a.75.75 0 1 1-1.06-1.06l3.72-3.72H5.75A.75.75 0 0 1 5 12.75z"/>
        </svg>
        Открыть ссылку оплаты
      </a>
    </div>
  </main>
  </template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import QRCode from 'qrcode'
import { useRoute } from 'vue-router'

const route = useRoute()
const canvas = ref<HTMLCanvasElement | null>(null)
const qrImg = ref<string | null>(null)
const qrLink = ref<string | null>(null)

onMounted(() => {
  qrImg.value = (route.query.img as string) || null
  qrLink.value = (route.query.link as string) || null
  if (!qrImg.value) {
    const code = String(route.params.code)
    if (canvas.value) QRCode.toCanvas(canvas.value, code, { width: 280, color: { dark: '#000000', light: '#FFFFFF' } })
  }
})
</script>


