<template>
  <div class="min-h-screen bg-gradient-to-b from-secondary-900 via-black to-secondary-900">
    <header class="sticky top-0 z-30 backdrop-blur bg-black/40 border-b border-white/5">
      <nav class="container mx-auto px-4 h-14 flex items-center justify-between">
        <RouterLink to="/" class="flex items-center gap-2 group">
          <div class="w-7 h-7 rounded bg-primary-600 group-hover:scale-105 transition-transform"></div>
          <span class="font-montserrat text-white text-lg tracking-wide">Gastrodvor</span>
        </RouterLink>
        <div class="text-secondary-300 text-sm">Events & Tickets</div>
      </nav>
    </header>

    <main>
      <transition name="fade-scale" mode="out-in">
        <RouterView />
      </transition>
    </main>

    <footer class="mt-16 py-8 border-t border-white/5 text-center text-secondary-400 text-sm">
      <div class="container mx-auto px-4">© Gastrodvor · {{ new Date().getFullYear() }}</div>
    </footer>
  </div>
  </template>

<script setup lang="ts"></script>

<style>
html, body, #app { height: 100%; }

.fade-scale-enter-active,
.fade-scale-leave-active { transition: all .25s ease; }
.fade-scale-enter-from { opacity: 0; transform: translateY(10px) scale(0.98); }
.fade-scale-leave-to { opacity: 0; transform: translateY(-6px) scale(0.99); }
</style>


