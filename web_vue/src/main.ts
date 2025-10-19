import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { router } from '@/app/router'
import { i18n } from '@/app/i18n'
import App from '@/app/app.vue'
import '@/styles/main.css'

createApp(App).use(createPinia()).use(router).use(i18n).mount('#app')


