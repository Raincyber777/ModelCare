import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { authApi } from '@/api'
import type { SessionUser } from '@/types'

const STORAGE_KEY = 'care.session'
const TOKEN_KEY = 'care.token'

/** 从 localStorage 恢复已持久化的会话（刷新页面后不丢登录态） */
function restoreUser(): SessionUser | null {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    const token = localStorage.getItem(TOKEN_KEY)
    if (!raw || !token) return null
    const parsed = JSON.parse(raw) as SessionUser
    return { ...parsed, demo: false }
  } catch {
    return null
  }
}

export const useSessionStore = defineStore('session', () => {
  const user = ref<SessionUser | null>(restoreUser())
  const token = ref<string>(localStorage.getItem(TOKEN_KEY) || '')
  const restoring = ref(false)

  const isAuthenticated = computed(() => Boolean(user.value))
  const displayName = computed(() => user.value?.name || '未登录')

  function persist() {
    if (user.value) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(user.value))
      localStorage.setItem(TOKEN_KEY, token.value)
    } else {
      localStorage.removeItem(STORAGE_KEY)
      localStorage.removeItem(TOKEN_KEY)
    }
  }

  /** 调用后端登录接口，成功后写入会话与令牌 */
  async function login(account: string, password: string): Promise<void> {
    const payload = await authApi.login(account, password)
    token.value = payload.token
    user.value = { ...payload.user, demo: false }
    persist()
  }

  /** 刷新页面后用已有令牌向后端核实身份，失败则清会话 */
  async function restore(): Promise<void> {
    if (!token.value) return
    restoring.value = true
    try {
      const payload = await authApi.me()
      token.value = payload.token || token.value
      user.value = { ...payload.user, demo: false }
      persist()
    } catch {
      user.value = null
      token.value = ''
      persist()
    } finally {
      restoring.value = false
    }
  }

  /** 登出：先吊销后端令牌，再清空本地会话 */
  async function logout(): Promise<void> {
    try {
      if (token.value) await authApi.logout()
    } catch {
      // 网络异常时本地仍直接登出
    }
    user.value = null
    token.value = ''
    persist()
  }

  return { user, token, isAuthenticated, displayName, restoring, login, logout, restore }
})
