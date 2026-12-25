import { defineStore } from 'pinia'
import type { SessionUser } from '@/types'

const STORAGE_KEY = 'care.session'

/** 演示会话：未接入统一认证，登录仅在前端建立本地会话 */
export const useSessionStore = defineStore('session', {
  state: () => ({
    user: null as SessionUser | null,
    remember: localStorage.getItem('care.remember') === '1',
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.user),
    displayName: (state) => state.user?.name ?? '未登录',
  },
  actions: {
    restore() {
      const raw = localStorage.getItem(STORAGE_KEY)
      if (!raw) return
      try {
        this.user = JSON.parse(raw) as SessionUser
      } catch {
        localStorage.removeItem(STORAGE_KEY)
      }
    },
    signIn(account: string, remember: boolean) {
      const user: SessionUser = {
        name: account.toLowerCase() === 'demo' ? '演示账号' : account,
        role: '护理主管 · 演示角色',
        account,
        demo: true,
      }
      this.user = user
      localStorage.setItem(STORAGE_KEY, JSON.stringify(user))
      localStorage.setItem('care.remember', remember ? '1' : '0')
      this.remember = remember
    },
    signOut() {
      this.user = null
      localStorage.removeItem(STORAGE_KEY)
      localStorage.removeItem('care.token')
    },
  },
})
