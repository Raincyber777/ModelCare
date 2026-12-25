import { defineStore } from 'pinia'
import type { ToastItem, Tone } from '@/types'

let toastSeq = 0

export const useUiStore = defineStore('ui', {
  state: () => ({
    sidebarCollapsed: localStorage.getItem('care.sidebar') === 'collapsed',
    mobileNavOpen: false,
    theme: (localStorage.getItem('care.theme') as 'light' | 'dark') || 'light',
    toasts: [] as ToastItem[],
    commandOpen: false,
  }),
  actions: {
    toggleSidebar() {
      this.sidebarCollapsed = !this.sidebarCollapsed
      localStorage.setItem('care.sidebar', this.sidebarCollapsed ? 'collapsed' : 'expanded')
    },
    toggleMobileNav() {
      this.mobileNavOpen = !this.mobileNavOpen
    },
    setTheme(theme: 'light' | 'dark') {
      this.theme = theme
      document.documentElement.dataset.theme = theme
      localStorage.setItem('care.theme', theme)
    },
    toggleTheme() {
      this.setTheme(this.theme === 'light' ? 'dark' : 'light')
    },
    notify(title: string, options: { description?: string; tone?: Tone; duration?: number } = {}) {
      const id = ++toastSeq
      this.toasts.push({ id, title, description: options.description, tone: options.tone ?? 'info' })
      window.setTimeout(() => this.dismiss(id), options.duration ?? 4200)
      return id
    },
    dismiss(id: number) {
      this.toasts = this.toasts.filter((t) => t.id !== id)
    },
  },
})
