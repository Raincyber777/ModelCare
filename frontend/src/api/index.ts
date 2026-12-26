/**
 * 统一 API 门面
 * ------------------------------------------------------------------
 * VITE_USE_MOCK=false（默认，见 .env.development）→ 走 Django REST API（/api/v1）。
 * VITE_USE_MOCK=true                        → 走独立 Mock 数据层，界面显式标注演示数据。
 * 页面只调用这一层，不直接依赖 Mock 或 Axios，便于后续替换为真实推理数据。
 */
import { http, type ApiPage } from './client'
import { mockService, type AudioQuery, type EventQuery, type VideoSourcePayload } from './mockService'
import type {
  AudioEvent,
  AudioInput,
  BehaviorCategory,
  CacheStatus,
  EdgeDevice,
  LoginPayload,
  ModelItem,
  OverviewPayload,
  Paginated,
  RecognitionEvent,
  SyncBatch,
  TrendPoint,
  VideoSource,
} from '@/types'

export const USE_MOCK = import.meta.env.VITE_USE_MOCK !== 'false'

function toPaginated<T>(page: ApiPage<T>): Paginated<T> {
  return { items: page.results, total: page.count }
}

export const authApi = {
  /** 账号密码登录，后端签发 Token */
  login(account: string, password: string): Promise<LoginPayload> {
    return http
      .post<LoginPayload>('/system/auth/login/', { account, password })
      .then((r) => r.data)
  },
  /** 获取当前登录用户（用于刷新页面后恢复会话） */
  me(): Promise<LoginPayload> {
    return http.get<LoginPayload>('/system/auth/me/').then((r) => r.data)
  },
  /** 吊销当前 Token */
  logout(): Promise<{ detail: string }> {
    return http.post<{ detail: string }>('/system/auth/logout/').then((r) => r.data)
  },
}

export const api = {
  getOverview(): Promise<OverviewPayload> {
    if (USE_MOCK) return mockService.getOverview()
    return http.get<OverviewPayload>('/system/overview/').then((r) => r.data)
  },

  getTrend(range: '24h' | '7d' | '30d'): Promise<TrendPoint[]> {
    if (USE_MOCK) return mockService.getTrend(range)
    return http.get<TrendPoint[]>('/system/trend/', { params: { range } }).then((r) => r.data)
  },

  listSources(): Promise<VideoSource[]> {
    if (USE_MOCK) return mockService.listSources()
    return http.get<ApiPage<VideoSource>>('/video/sources/').then((r) => r.data.results)
  },

  createSource(payload: VideoSourcePayload): Promise<VideoSource> {
    if (USE_MOCK) return mockService.createSource(payload)
    return http.post<VideoSource>('/video/sources/', payload).then((r) => r.data)
  },

  updateSource(id: string, payload: Partial<VideoSourcePayload>): Promise<VideoSource> {
    if (USE_MOCK) return mockService.updateSource(id, payload)
    return http.patch<VideoSource>(`/video/sources/${id}/`, payload).then((r) => r.data)
  },

  deleteSource(id: string): Promise<void> {
    if (USE_MOCK) return mockService.deleteSource(id)
    return http.delete(`/video/sources/${id}/`).then(() => undefined)
  },

  testSource(id: string) {
    if (USE_MOCK) return mockService.testSource(id)
    return http
      .post<{ ok: boolean; latencyMs: number | null; message: string }>(
        `/video/sources/${id}/test-connection/`,
      )
      .then((r) => r.data)
  },

  listCategories(): Promise<BehaviorCategory[]> {
    if (USE_MOCK) return mockService.listCategories()
    return http.get<BehaviorCategory[]>('/recognition/categories/').then((r) => r.data)
  },

  listEvents(query: EventQuery = {}): Promise<Paginated<RecognitionEvent>> {
    if (USE_MOCK) return mockService.listEvents(query)
    return http
      .get<ApiPage<RecognitionEvent>>('/recognition/events/', { params: query })
      .then((r) => toPaginated(r.data))
  },

  reviewEvent(id: string, action: 'confirm' | 'dismiss'): Promise<RecognitionEvent> {
    if (USE_MOCK) return mockService.reviewEvent(id, action)
    return http
      .post<RecognitionEvent>(`/recognition/events/${id}/review/`, { action })
      .then((r) => r.data)
  },

  listAudioEvents(query: AudioQuery = {}): Promise<Paginated<AudioEvent>> {
    if (USE_MOCK) return mockService.listAudioEvents(query)
    return http
      .get<ApiPage<AudioEvent>>('/audio/events/', { params: query })
      .then((r) => toPaginated(r.data))
  },

  listAudioInputs(): Promise<AudioInput[]> {
    if (USE_MOCK) return mockService.listAudioInputs()
    return http.get<ApiPage<AudioInput>>('/audio/inputs/').then((r) => r.data.results)
  },

  /** 上传音频特征到后端，调千问判断事件类型（命中配对行为时后端自动做音视频融合） */
  analyzeAudio(payload: {
    volume: number
    peak: number
    frequency: 'low' | 'mid' | 'high'
    duration: number
    inputId?: string
  }): Promise<{
    detected: boolean
    type?: string
    confidence?: number
    reason?: string
    eventId?: string
    linkedRecognitionId?: string | null
  }> {
    return http.post('/audio/analyze/', payload).then((r) => r.data)
  },

  /** 系统能力概览：顶部状态条据此显示推理服务是否已接入云端模型 */
  getSystemInfo(): Promise<{ inferenceConnected: boolean; inferenceBackend?: string; edgeNodes: number; models: number }> {
    if (USE_MOCK) return Promise.resolve({ inferenceConnected: false, edgeNodes: 2, models: 5 })
    return http.get('/system/info/').then((r) => r.data)
  },

  /** 上传监控画面抽帧到后端，调千问视觉模型判断行为类别（演示视频识别，不走 mock） */
  analyzeVideoFrame(payload: {
    frame: string
    sourceId?: string
    timestampSec?: number
  }): Promise<{
    detected: boolean
    extended?: boolean
    reason?: string
    event?: RecognitionEvent
  }> {
    // 视觉模型响应偏慢，单独放宽超时
    return http.post('/video/analyze/', payload, { timeout: 30_000 }).then((r) => r.data)
  },

  listEdgeDevices(): Promise<EdgeDevice[]> {
    if (USE_MOCK) return mockService.listEdgeDevices()
    return http.get<ApiPage<EdgeDevice>>('/devices/edge/').then((r) => r.data.results)
  },

  listModels(): Promise<ModelItem[]> {
    if (USE_MOCK) return mockService.listModels()
    return http.get<ModelItem[]>('/recognition/models/').then((r) => r.data)
  },

  toggleModel(id: string, enabled: boolean): Promise<ModelItem> {
    if (USE_MOCK) return mockService.toggleModel(id, enabled)
    return http
      .post<ModelItem>(`/recognition/models/${id}/toggle/`, { enabled })
      .then((r) => r.data)
  },

  setModelLoadState(id: string, action: 'load' | 'unload'): Promise<ModelItem> {
    if (USE_MOCK) return mockService.setModelLoadState(id, action)
    return http
      .post<ModelItem>(`/recognition/models/${id}/load/`, { action })
      .then((r) => r.data)
  },

  /** 上传模型权重：multipart 导入（同 analyze* 一样始终走真实后端），onProgress 上报 0-100 */
  importModel(
    file: File,
    meta: { kind: 'video' | 'audio'; name?: string; version?: string },
    onProgress?: (percent: number) => void,
  ): Promise<ModelItem> {
    const form = new FormData()
    form.append('file', file)
    form.append('kind', meta.kind)
    if (meta.name) form.append('name', meta.name)
    if (meta.version) form.append('version', meta.version)
    return http
      .post<ModelItem>('/recognition/models/import/', form, {
        timeout: 300_000,
        onUploadProgress: (e) => {
          if (e.total) onProgress?.(Math.round((e.loaded / e.total) * 100))
        },
      })
      .then((r) => r.data)
  },

  getCacheStatus(): Promise<CacheStatus> {
    if (USE_MOCK) return mockService.getCacheStatus()
    return http.get<CacheStatus>('/system/cache/').then((r) => r.data)
  },

  listSyncBatches(): Promise<SyncBatch[]> {
    if (USE_MOCK) return mockService.listSyncBatches()
    return http.get<ApiPage<SyncBatch>>('/system/cache/batches/').then((r) => r.data.results)
  },

  triggerSync(): Promise<{ uploaded: number; remaining: number }> {
    if (USE_MOCK) return mockService.triggerSync()
    return http.post<{ uploaded: number; remaining: number }>('/system/cache/sync/').then((r) => r.data)
  },

  retryBatch(id: string): Promise<SyncBatch> {
    if (USE_MOCK) return mockService.retryBatch(id)
    return http.post<SyncBatch>(`/system/cache/batches/${id}/retry/`).then((r) => r.data)
  },

  setAutoResume(value: boolean): Promise<boolean> {
    if (USE_MOCK) return mockService.setAutoResume(value)
    return http.post<{ autoResume: boolean }>('/system/cache/auto-resume/', { value }).then((r) => r.data.autoResume)
  },
}

export type { AudioQuery, EventQuery, VideoSourcePayload }
