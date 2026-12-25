/**
 * Mock 数据服务（演示数据）
 * 所有方法返回值与 Django REST 接口保持一致的结构，便于直接切换。
 */
import type {
  AudioEvent,
  AudioInput,
  BehaviorCategory,
  CacheStatus,
  EdgeDevice,
  ModelItem,
  OverviewPayload,
  Paginated,
  RecognitionEvent,
  SyncBatch,
  TrendPoint,
  VideoSource,
} from '@/types'
import {
  audioEventList,
  audioInputs,
  behaviorCategories,
  cacheStatus,
  edgeDevices,
  models,
  overview,
  recognitionEvents,
  syncBatches,
  trend24h,
  trend7d,
  videoSources,
  withLatency,
} from '@/mock/dataset'

export interface EventQuery {
  search?: string
  categoryCode?: string
  sourceId?: string
  status?: string
  minConfidence?: number
  from?: string
  to?: string
  page?: number
  pageSize?: number
  sort?: 'time_desc' | 'time_asc' | 'confidence_desc'
}

export interface AudioQuery {
  type?: string
  linked?: 'all' | 'linked' | 'unlinked'
  page?: number
  pageSize?: number
}

export type VideoSourcePayload = {
  name: string
  area: string
  rtsp: string
  resolution: string
  recognitionEnabled: boolean
}

/* 会话内可变副本：新增/编辑设备后的交互可真实生效 */
let sources: VideoSource[] = [...videoSources]
let events: RecognitionEvent[] = [...recognitionEvents]
let audioEvents: AudioEvent[] = [...audioEventList]
let modelList: ModelItem[] = models.map((m) => ({ ...m }))
let batches: SyncBatch[] = [...syncBatches]
let cache: CacheStatus = { ...cacheStatus }
let deviceList: EdgeDevice[] = edgeDevices.map((d) => ({ ...d }))

function filterEvents(query: EventQuery): RecognitionEvent[] {
  const { search = '', categoryCode, sourceId, status, minConfidence, from, to } = query
  const keyword = search.trim().toLowerCase()
  let result = events.filter((e) => {
    if (keyword) {
      const hay = `${e.id} ${e.categoryName} ${e.sourceName} ${e.area}`.toLowerCase()
      if (!hay.includes(keyword)) return false
    }
    if (categoryCode && e.categoryCode !== categoryCode) return false
    if (sourceId && e.sourceId !== sourceId) return false
    if (status && e.status !== status) return false
    if (minConfidence !== undefined && e.confidence < minConfidence) return false
    if (from && new Date(e.startedAt) < new Date(from)) return false
    if (to && new Date(e.startedAt) > new Date(to)) return false
    return true
  })
  const sort = query.sort ?? 'time_desc'
  result = result.sort((a, b) => {
    if (sort === 'confidence_desc') return b.confidence - a.confidence
    if (sort === 'time_asc') return +new Date(a.startedAt) - +new Date(b.startedAt)
    return +new Date(b.startedAt) - +new Date(a.startedAt)
  })
  return result
}

export const mockService = {
  async getOverview(): Promise<OverviewPayload> {
    return withLatency({
      ...overview,
      metrics: {
        ...overview.metrics,
        videoOnline: sources.filter((s) => s.status === 'online' || s.status === 'degraded').length,
        videoTotal: sources.length,
      },
      recentEvents: events.slice(0, 6),
      sources,
      cache,
    })
  },

  async getTrend(range: '24h' | '7d' | '30d'): Promise<TrendPoint[]> {
    if (range === '7d') return withLatency(trend7d, 200)
    if (range === '30d') {
      const month = Array.from({ length: 30 }, (_, i) => ({
        label: `${i + 1} 日`,
        recognitions: 90 + Math.round(60 * Math.abs(Math.sin(i / 3))),
        audioEvents: 12 + Math.round(18 * Math.abs(Math.cos(i / 4))),
      }))
      return withLatency(month, 200)
    }
    return withLatency(trend24h, 200)
  },

  async listSources(): Promise<VideoSource[]> {
    return withLatency([...sources])
  },

  async createSource(payload: VideoSourcePayload): Promise<VideoSource> {
    const created: VideoSource = {
      id: `cam-${Math.random().toString(36).slice(2, 6)}`,
      ...payload,
      fps: 0,
      status: 'connecting',
      lastConnectedAt: null,
      latencyMs: null,
      origin: 'demo',
      note: '演示数据：新增后尚未完成真实连接握手',
    }
    sources = [created, ...sources]
    return withLatency(created, 380)
  },

  async updateSource(id: string, payload: Partial<VideoSourcePayload>): Promise<VideoSource> {
    sources = sources.map((s) => (s.id === id ? { ...s, ...payload } : s))
    return withLatency(sources.find((s) => s.id === id)!, 320)
  },

  async deleteSource(id: string): Promise<void> {
    sources = sources.filter((s) => s.id !== id)
    return withLatency(undefined, 260)
  },

  async testSource(id: string): Promise<{ ok: boolean; latencyMs: number | null; message: string }> {
    const target = sources.find((s) => s.id === id)
    await withLatency(undefined, 900)
    if (!target) return { ok: false, latencyMs: null, message: '设备不存在' }
    const ok = target.status === 'online' || target.status === 'degraded'
    return {
      ok,
      latencyMs: ok ? target.latencyMs : null,
      message: ok
        ? '演示结果：RTSP 握手成功，已获取视频流参数（未执行真实连接）'
        : '演示结果：RTSP 连接失败，请检查地址与网络（未执行真实连接）',
    }
  },

  async listCategories(): Promise<BehaviorCategory[]> {
    return withLatency(behaviorCategories)
  },

  async listEvents(query: EventQuery = {}): Promise<Paginated<RecognitionEvent>> {
    const filtered = filterEvents(query)
    const page = query.page ?? 1
    const pageSize = query.pageSize ?? 10
    const start = (page - 1) * pageSize
    return withLatency({ items: filtered.slice(start, start + pageSize), total: filtered.length })
  },

  async reviewEvent(id: string, action: 'confirm' | 'dismiss'): Promise<RecognitionEvent> {
    events = events.map((e) =>
      e.id === id ? { ...e, status: action === 'confirm' ? 'confirmed' : 'invalid' } : e,
    )
    return withLatency(events.find((e) => e.id === id)!, 240)
  },

  async listAudioEvents(query: AudioQuery = {}): Promise<Paginated<AudioEvent>> {
    let result = audioEvents.filter((e) => {
      if (query.type && e.type !== query.type) return false
      if (query.linked === 'linked' && !e.linkedRecognitionId) return false
      if (query.linked === 'unlinked' && e.linkedRecognitionId) return false
      return true
    })
    result = result.sort((a, b) => +new Date(b.occurredAt) - +new Date(a.occurredAt))
    const page = query.page ?? 1
    const pageSize = query.pageSize ?? 8
    const start = (page - 1) * pageSize
    return withLatency({ items: result.slice(start, start + pageSize), total: result.length })
  },

  async listAudioInputs(): Promise<AudioInput[]> {
    return withLatency(audioInputs)
  },

  async listEdgeDevices(): Promise<EdgeDevice[]> {
    return withLatency(deviceList)
  },

  async listModels(): Promise<ModelItem[]> {
    return withLatency(modelList)
  },

  async toggleModel(id: string, enabled: boolean): Promise<ModelItem> {
    modelList = modelList.map((m) => (m.id === id ? { ...m, enabled } : m))
    return withLatency(modelList.find((m) => m.id === id)!, 220)
  },

  async setModelLoadState(id: string, action: 'load' | 'unload'): Promise<ModelItem> {
    await withLatency(undefined, 700)
    modelList = modelList.map((m) => {
      if (m.id !== id) return m
      if (m.fileState === 'missing' && action === 'load') return { ...m, loadState: 'failed' }
      return { ...m, loadState: action === 'load' ? 'loaded' : 'unloaded' }
    })
    return modelList.find((m) => m.id === id)!
  },

  async getCacheStatus(): Promise<CacheStatus> {
    return withLatency({ ...cache })
  },

  async listSyncBatches(): Promise<SyncBatch[]> {
    return withLatency([...batches])
  },

  async triggerSync(): Promise<{ uploaded: number; remaining: number }> {
    await withLatency(undefined, 1_200)
    const uploaded = cache.pendingUpload
    cache = {
      ...cache,
      pendingUpload: 0,
      uploadedToday: cache.uploadedToday + uploaded,
      lastSyncAt: new Date().toISOString(),
    }
    batches = [
      {
        id: `batch-${Math.floor(Math.random() * 9_000 + 1_000)}`,
        createdAt: new Date().toISOString(),
        recordCount: uploaded,
        sizeBytes: uploaded * 154_000,
        state: 'uploaded',
        attempts: 1,
        origin: 'demo',
      },
      ...batches.filter((b) => b.state !== 'pending'),
    ]
    return { uploaded, remaining: 0 }
  },

  async retryBatch(id: string): Promise<SyncBatch> {
    await withLatency(undefined, 900)
    batches = batches.map((b) =>
      b.id === id
        ? { ...b, state: 'uploaded', attempts: b.attempts + 1, error: undefined }
        : b,
    )
    cache = { ...cache, failedCount: Math.max(0, cache.failedCount - 1) }
    return batches.find((b) => b.id === id)!
  },

  async setAutoResume(value: boolean): Promise<boolean> {
    cache = { ...cache, autoResume: value }
    return withLatency(value, 180)
  },
}
