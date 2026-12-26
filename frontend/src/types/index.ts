/** 数据来源标记：演示数据与真实数据必须可区分 */
export type DataOrigin = 'demo' | 'live'

/** 通用状态语气，用于统一配色语义 */
export type Tone = 'ok' | 'warn' | 'danger' | 'idle' | 'info'

export type DeviceStatus = 'online' | 'offline' | 'connecting' | 'degraded'

export interface VideoSource {
  id: string
  name: string
  area: string
  rtsp: string
  resolution: string
  fps: number
  status: DeviceStatus
  lastConnectedAt: string | null
  recognitionEnabled: boolean
  latencyMs: number | null
  origin: DataOrigin
  note?: string
}

export interface EdgeDevice {
  id: string
  name: string
  serial: string
  location: string
  /** 硬件型号来自实际配置，未填写时保持空值，不做默认假设 */
  hardwareModel: string | null
  /** 算力（TOPS）仅在实际配置时展示 */
  tops: number | null
  accelerator: 'GPU' | 'NPU' | 'CPU' | null
  status: 'online' | 'offline' | 'provisioning'
  cpuPercent: number | null
  memoryPercent: number | null
  acceleratorPercent: number | null
  temperatureC: number | null
  inferenceLatencyMs: number | null
  network: 'wired' | 'wireless' | 'disconnected'
  modelDeployState: 'deployed' | 'pending' | 'none'
  deployedModels: number
  /** 最近心跳时间：由节点上报，未接入时为空 */
  lastHeartbeatAt: string | null
  origin: DataOrigin
}

export type BehaviorSlotState = 'configured' | 'unconfigured'

export interface BehaviorCategory {
  code: string
  index: number
  name: string
  state: BehaviorSlotState
  origin: DataOrigin
  description?: string
}

export type RecognitionStatus = 'confirmed' | 'review' | 'invalid' | 'processing'

export interface RecognitionEvent {
  id: string
  categoryCode: string
  categoryName: string
  confidence: number
  startedAt: string
  endedAt: string | null
  durationSec: number | null
  sourceId: string
  sourceName: string
  area: string
  audioEventIds: string[]
  status: RecognitionStatus
  modelVersion: string
  origin: DataOrigin
  note?: string
}

export type AudioEventType = 'call' | 'water' | 'impact'

export interface AudioEvent {
  id: string
  type: AudioEventType
  confidence: number
  occurredAt: string
  inputId: string | null
  linkedRecognitionId: string | null
  status: 'confirmed' | 'review'
  origin: DataOrigin
}

export interface AudioInput {
  id: string
  name: string
  kind: string
  sampleRate: number | null
  channels: number | null
  status: 'unconfigured' | 'connected'
  origin: DataOrigin
}

export type ModelKind = 'video' | 'audio'

export interface ModelItem {
  id: string
  kind: ModelKind
  name: string
  version: string
  format: string
  fileState: 'verified' | 'missing'
  loadState: 'loaded' | 'unloaded' | 'failed'
  runtime: string | null
  sizeMb: number | null
  updatedAt: string
  enabled: boolean
  description: string
  origin: DataOrigin
}

export interface CacheStatus {
  networkState: 'online' | 'degraded' | 'offline'
  cachedRecords: number
  cachedBytes: number
  capacityBytes: number
  pendingUpload: number
  uploadedToday: number
  failedCount: number
  lastSyncAt: string | null
  autoResume: boolean
  origin: DataOrigin
}

export interface SyncBatch {
  id: string
  createdAt: string
  recordCount: number
  sizeBytes: number
  state: 'uploaded' | 'pending' | 'failed'
  attempts: number
  error?: string
  origin: DataOrigin
}

export interface OverviewMetrics {
  videoOnline: number
  videoTotal: number
  activeTasks: number
  todayRecognitions: number
  todayAudioEvents: number
  pendingReview: number
  systemState: 'running' | 'degraded' | 'paused'
  uptimeHours: number
  lastEventAt: string | null
  origin: DataOrigin
}

export interface TrendPoint {
  label: string
  recognitions: number
  audioEvents: number
}

export interface OverviewPayload {
  metrics: OverviewMetrics
  trend: TrendPoint[]
  distribution: { code: string; name: string; value: number }[]
  recentEvents: RecognitionEvent[]
  sources: VideoSource[]
  cache: CacheStatus
}

export interface Paginated<T> {
  items: T[]
  total: number
}

export interface ToastItem {
  id: number
  tone: Tone
  title: string
  description?: string
}

export interface SessionUser {
  name: string
  role: string
  account: string
  isStaff?: boolean
  demo: boolean
}

/** 后端登录接口返回结构 */
export interface LoginPayload {
  token: string
  user: SessionUser
}
