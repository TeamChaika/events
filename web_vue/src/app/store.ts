import { defineStore } from 'pinia'

export const useAppStore = defineStore('app', {
  state: () => ({
    theme: 'system' as 'light' | 'dark' | 'system',
    locale: 'ru',
    session: null as unknown | null,
  }),
  actions: {
    setTheme(theme: 'light' | 'dark' | 'system') { this.theme = theme },
    setLocale(locale: string) { this.locale = locale },
    setSession(session: unknown | null) { this.session = session },
  },
})


