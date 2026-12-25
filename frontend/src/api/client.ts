import axios from 'axios'

/**
 * Axios 实例：开发环境经 Vite 代理转发到 Django（127.0.0.1:8000）。
 * 真实接入后，此处的拦截器负责注入令牌与统一错误结构。
 */
export const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 15_000,
  headers: { 'Content-Type': 'application/json' },
})

http.interceptors.request.use((config) => {
  const token = localStorage.getItem('care.token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

http.interceptors.response.use(
  (response) => response,
  (error) => {
    const detail =
      error?.response?.data?.detail ||
      error?.response?.data?.message ||
      error?.message ||
      '请求失败，请检查后端服务是否已启动'
    return Promise.reject(new Error(detail))
  },
)

/** 后端统一分页结构 */
export interface ApiPage<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1'
