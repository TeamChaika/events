import { createRouter, createWebHistory } from 'vue-router'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'event-list', component: () => import('@/pages/event_list/event_list.vue') },
    { path: '/event/:id', name: 'event', component: () => import('@/pages/event/event.vue'), props: true },
    { path: '/ticket/:id', name: 'ticket', component: () => import('@/pages/ticket/ticket.vue'), props: true },
    { path: '/qrcode/:code', name: 'qrcode', component: () => import('@/pages/qrcode/qrcode.vue'), props: true },
    { path: '/loading', name: 'loading', component: () => import('@/pages/loading/loading.vue') },
    { path: '/new-year-party9', name: 'new-year-party9', component: () => import('@/pages/new_year_party9/new_year_party9.vue') },
  ],
})


