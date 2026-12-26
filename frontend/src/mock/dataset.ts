/**
 * 独立 Mock 数据层（演示数据）
 * ------------------------------------------------------------------
 * 说明：
 * - 本文件全部内容均为「演示数据」，每条记录带 origin: 'demo'。
 * - 界面上的演示数据均通过 DemoBadge / 顶部提示显式标注，不代表真实 AI 推理结果。
 * - 设备硬件型号、TOPS 算力、音频采集设备等尚未真实接入的字段保持 null / 未配置，
 *   不做任何默认假设。
 * - 切换真实后端：设置 VITE_USE_MOCK=false，前端将通过 Axios 调用 Django 接口。
 */
import type {
  AudioEvent,
  AudioInput,
  BehaviorCategory,
  CacheStatus,
  EdgeDevice,
  ModelItem,
  OverviewPayload,
  RecognitionEvent,
  SyncBatch,
  TrendPoint,
  VideoSource,
} from '@/types'

const now = new Date()
const iso = (minutesAgo: number) => new Date(now.getTime() - minutesAgo * 60_000).toISOString()
const isoSec = (secondsAgo: number) => new Date(now.getTime() - secondsAgo * 1000).toISOString()

/* —— 视频源 —— */
export const videoSources: VideoSource[] = [
  {
    id: 'cam-01',
    name: '起居厅 · 主视角',
    area: '东区一层 · 公共起居厅',
    rtsp: 'rtsp://viewer:care2026@192.168.10.21:554/live/ch01',
    resolution: '1920×1080',
    fps: 25,
    status: 'online',
    lastConnectedAt: isoSec(12),
    recognitionEnabled: true,
    latencyMs: 118,
    origin: 'demo',
  },
  {
    id: 'cam-02',
    name: '餐厅 · 全景',
    area: '东区一层 · 餐厅',
    rtsp: 'rtsp://viewer:care2026@192.168.10.22:554/live/ch02',
    resolution: '1920×1080',
    fps: 25,
    status: 'online',
    lastConnectedAt: isoSec(20),
    recognitionEnabled: true,
    latencyMs: 126,
    origin: 'demo',
  },
  {
    id: 'cam-03',
    name: '二层走廊 · 东段',
    area: '东区二层 · 走廊',
    rtsp: 'rtsp://viewer:care2026@192.168.10.23:554/live/ch03',
    resolution: '1280×720',
    fps: 20,
    status: 'online',
    lastConnectedAt: isoSec(31),
    recognitionEnabled: true,
    latencyMs: 141,
    origin: 'demo',
  },
  {
    id: 'cam-04',
    name: '康复活动室',
    area: '东区二层 · 康复活动室',
    rtsp: 'rtsp://viewer:care2026@192.168.10.24:554/live/ch04',
    resolution: '1280×720',
    fps: 9,
    status: 'degraded',
    lastConnectedAt: isoSec(48),
    recognitionEnabled: true,
    latencyMs: 268,
    origin: 'demo',
    note: '实际帧率低于配置值，可能存在网络抖动',
  },
  {
    id: 'cam-05',
    name: '浴室前室',
    area: '东区二层 · 浴室前室',
    rtsp: 'rtsp://viewer:care2026@192.168.10.25:554/live/ch05',
    resolution: '1280×720',
    fps: 0,
    status: 'offline',
    lastConnectedAt: iso(186),
    recognitionEnabled: false,
    latencyMs: null,
    origin: 'demo',
    note: '视频源未响应 RTSP DESCRIBE 请求',
  },
  {
    id: 'cam-06',
    name: '201 双人间',
    area: '东区二层 · 201 房间',
    rtsp: 'rtsp://viewer:care2026@192.168.10.26:554/live/ch06',
    resolution: '1280×720',
    fps: 25,
    status: 'online',
    lastConnectedAt: isoSec(26),
    recognitionEnabled: true,
    latencyMs: 132,
    origin: 'demo',
  },
  {
    id: 'cam-07',
    name: '护理站通道',
    area: '东区一层 · 护理站',
    rtsp: 'rtsp://viewer:care2026@192.168.10.27:554/live/ch07',
    resolution: '1920×1080',
    fps: 0,
    status: 'connecting',
    lastConnectedAt: iso(9),
    recognitionEnabled: true,
    latencyMs: null,
    origin: 'demo',
    note: '正在建立 RTSP 会话',
  },
  {
    id: 'cam-08',
    name: '户外连廊',
    area: '东区 · 户外连廊',
    rtsp: 'rtsp://viewer:care2026@192.168.10.28:554/live/ch08',
    resolution: '1280×720',
    fps: 20,
    status: 'online',
    lastConnectedAt: isoSec(44),
    recognitionEnabled: false,
    latencyMs: 156,
    origin: 'demo',
  },
]

/* —— 12 类护理行为槽位：仅 4 类为演示配置，其余保持待配置 —— */
export const behaviorCategories: BehaviorCategory[] = [
  {
    code: 'assist_feeding',
    index: 1,
    name: '协助进食',
    state: 'configured',
    origin: 'demo',
    description: '演示配置：识别进餐过程中的喂食、递送餐具等动作。',
  },
  {
    code: 'assist_drinking',
    index: 2,
    name: '协助饮水',
    state: 'configured',
    origin: 'demo',
    description: '演示配置：与「水声」音频事件联动判断饮水行为。',
  },
  {
    code: 'reposition',
    index: 3,
    name: '体位调整',
    state: 'configured',
    origin: 'demo',
    description: '演示配置：翻身、坐起、移位等体位变换动作。',
  },
  {
    code: 'call_response',
    index: 4,
    name: '呼叫响应',
    state: 'configured',
    origin: 'demo',
    description: '演示配置：与「呼叫」音频事件关联的响应行为。',
  },
  ...Array.from({ length: 8 }, (_, i) => ({
    code: `slot-${String(i + 5).padStart(2, '0')}`,
    index: i + 5,
    name: `类别 ${String(i + 5).padStart(2, '0')}`,
    state: 'unconfigured' as const,
    origin: 'demo' as const,
    description: '该类别尚未确认，保留槽位等待业务方配置，系统不会据此产生识别结果。',
  })),
]

const cat = (code: string) => behaviorCategories.find((c) => c.code === code)!

/* —— 识别事件（演示）—— */
const eventSeeds: Array<{
  code: string
  conf: number
  startMin: number
  durSec: number
  cam: string
  status: RecognitionEvent['status']
  audio?: AudioEvent['type']
}> = [
  { code: 'assist_feeding', conf: 0.94, startMin: 6, durSec: 512, cam: 'cam-02', status: 'confirmed' },
  { code: 'call_response', conf: 0.89, startMin: 14, durSec: 96, cam: 'cam-03', status: 'review', audio: 'call' },
  { code: 'assist_drinking', conf: 0.87, startMin: 22, durSec: 74, cam: 'cam-01', status: 'confirmed', audio: 'water' },
  { code: 'reposition', conf: 0.91, startMin: 35, durSec: 188, cam: 'cam-06', status: 'confirmed' },
  { code: 'assist_feeding', conf: 0.76, startMin: 48, durSec: 340, cam: 'cam-02', status: 'review' },
  { code: 'reposition', conf: 0.66, startMin: 63, durSec: 121, cam: 'cam-06', status: 'invalid' },
  { code: 'assist_drinking', conf: 0.93, startMin: 82, durSec: 65, cam: 'cam-01', status: 'confirmed', audio: 'water' },
  { code: 'call_response', conf: 0.84, startMin: 96, durSec: 143, cam: 'cam-03', status: 'confirmed', audio: 'call' },
  { code: 'assist_feeding', conf: 0.9, startMin: 118, durSec: 468, cam: 'cam-02', status: 'confirmed' },
  { code: 'reposition', conf: 0.95, startMin: 142, durSec: 205, cam: 'cam-06', status: 'confirmed' },
  { code: 'assist_drinking', conf: 0.71, startMin: 168, durSec: 58, cam: 'cam-08', status: 'review', audio: 'water' },
  { code: 'call_response', conf: 0.88, startMin: 191, durSec: 84, cam: 'cam-03', status: 'confirmed', audio: 'call' },
  { code: 'assist_feeding', conf: 0.92, startMin: 226, durSec: 396, cam: 'cam-02', status: 'confirmed' },
  { code: 'reposition', conf: 0.81, startMin: 268, durSec: 162, cam: 'cam-06', status: 'review' },
  { code: 'assist_drinking', conf: 0.9, startMin: 302, durSec: 71, cam: 'cam-01', status: 'confirmed', audio: 'water' },
  { code: 'call_response', conf: 0.79, startMin: 344, durSec: 118, cam: 'cam-03', status: 'review', audio: 'impact' },
  { code: 'assist_feeding', conf: 0.85, startMin: 388, durSec: 452, cam: 'cam-02', status: 'confirmed' },
  { code: 'reposition', conf: 0.93, startMin: 432, durSec: 174, cam: 'cam-06', status: 'confirmed' },
  { code: 'assist_drinking', conf: 0.74, startMin: 486, durSec: 49, cam: 'cam-08', status: 'invalid' },
  { code: 'call_response', conf: 0.86, startMin: 521, durSec: 132, cam: 'cam-03', status: 'confirmed', audio: 'call' },
  { code: 'assist_feeding', conf: 0.91, startMin: 604, durSec: 421, cam: 'cam-02', status: 'confirmed' },
  { code: 'reposition', conf: 0.82, startMin: 668, durSec: 196, cam: 'cam-06', status: 'review' },
  { code: 'assist_drinking', conf: 0.88, startMin: 742, durSec: 68, cam: 'cam-01', status: 'confirmed', audio: 'water' },
  { code: 'call_response', conf: 0.77, startMin: 812, durSec: 104, cam: 'cam-03', status: 'invalid', audio: 'impact' },
  { code: 'assist_feeding', conf: 0.89, startMin: 903, durSec: 388, cam: 'cam-02', status: 'confirmed' },
  { code: 'reposition', conf: 0.94, startMin: 1_012, durSec: 212, cam: 'cam-06', status: 'confirmed' },
]

const audioEvents: AudioEvent[] = []

export const recognitionEvents: RecognitionEvent[] = eventSeeds.map((seed, i) => {
  const source = videoSources.find((s) => s.id === seed.cam)!
  const start = iso(seed.startMin)
  const event: RecognitionEvent = {
    id: `rec-${String(2_401 - i)}`,
    categoryCode: seed.code,
    categoryName: cat(seed.code).name,
    confidence: seed.conf,
    startedAt: start,
    endedAt: new Date(new Date(start).getTime() + seed.durSec * 1000).toISOString(),
    durationSec: seed.durSec,
    sourceId: source.id,
    sourceName: source.name,
    area: source.area,
    audioEventIds: [],
    status: seed.status,
    modelVersion: 'care-vision v0.9.2（演示）',
    origin: 'demo',
  }
  if (seed.audio) {
    const audioId = `aud-${String(1_120 - i)}`
    audioEvents.push({
      id: audioId,
      type: seed.audio,
      confidence: Number((seed.conf - 0.03).toFixed(2)),
      occurredAt: start,
      inputId: null,
      linkedRecognitionId: event.id,
      status: seed.conf >= 0.85 ? 'confirmed' : 'review',
      origin: 'demo',
    })
    event.audioEventIds = [audioId]
  }
  return event
})

export const audioEventList = audioEvents

export const audioInputs: AudioInput[] = [
  {
    id: 'mic-slot-1',
    name: '环境音频输入 · 待接入',
    kind: '设备未配置',
    sampleRate: null,
    channels: null,
    status: 'unconfigured',
    origin: 'demo',
  },
]

/* —— 边缘设备 —— */
export const edgeDevices: EdgeDevice[] = [
  {
    id: 'edge-01',
    name: '边缘节点 · 东区护理站',
    serial: 'CARE-EA-0001',
    location: '东区一层 · 护理站设备柜',
    hardwareModel: null,
    tops: null,
    accelerator: null,
    status: 'online',
    cpuPercent: 38,
    memoryPercent: 61,
    acceleratorPercent: null,
    temperatureC: 46,
    inferenceLatencyMs: 132,
    network: 'wired',
    modelDeployState: 'pending',
    deployedModels: 0,
    lastHeartbeatAt: isoSec(12),
    origin: 'demo',
  },
  {
    id: 'edge-02',
    name: '边缘节点 · 西区接入位',
    serial: 'CARE-EA-0002',
    location: '西区一层 · 弱电间',
    hardwareModel: null,
    tops: null,
    accelerator: null,
    status: 'provisioning',
    cpuPercent: null,
    memoryPercent: null,
    acceleratorPercent: null,
    temperatureC: null,
    inferenceLatencyMs: null,
    network: 'disconnected',
    modelDeployState: 'none',
    deployedModels: 0,
    lastHeartbeatAt: null,
    origin: 'demo',
  },
  {
    id: 'edge-03',
    name: '边缘节点 · 备机',
    serial: 'CARE-EA-0003',
    location: '设备间 · 备件柜',
    hardwareModel: null,
    tops: null,
    accelerator: null,
    status: 'offline',
    cpuPercent: null,
    memoryPercent: null,
    acceleratorPercent: null,
    temperatureC: null,
    inferenceLatencyMs: null,
    network: 'disconnected',
    modelDeployState: 'none',
    deployedModels: 0,
    lastHeartbeatAt: iso(388),
    origin: 'demo',
  },
]

/* —— 模型 —— */
export const models: ModelItem[] = [
  {
    id: 'mdl-v-01',
    kind: 'video',
    name: '照护行为识别 · 基础模型',
    version: 'v0.9.2-demo',
    format: 'ONNX',
    fileState: 'verified',
    loadState: 'loaded',
    runtime: null,
    sizeMb: 46.8,
    updatedAt: iso(1_440),
    enabled: true,
    description: '演示模型记录：用于验证模型管理流程，未执行真实推理。',
    origin: 'demo',
  },
  {
    id: 'mdl-v-02',
    kind: 'video',
    name: '体位与移位辅助检测',
    version: 'v0.4.0-demo',
    format: 'PyTorch',
    fileState: 'verified',
    loadState: 'unloaded',
    runtime: null,
    sizeMb: 112.3,
    updatedAt: iso(4_320),
    enabled: false,
    description: '演示模型记录：等待在边缘节点完成部署后启用。',
    origin: 'demo',
  },
  {
    id: 'mdl-v-03',
    kind: 'video',
    name: '区域人员存在性检测',
    version: 'v0.2.1-demo',
    format: 'ONNX',
    fileState: 'missing',
    loadState: 'failed',
    runtime: null,
    sizeMb: null,
    updatedAt: iso(7_200),
    enabled: false,
    description: '演示异常态：模型文件缺失，无法加载。',
    origin: 'demo',
  },
  {
    id: 'mdl-a-01',
    kind: 'audio',
    name: '环境声音事件识别',
    version: 'v0.6.1-demo',
    format: 'ONNX',
    fileState: 'verified',
    loadState: 'loaded',
    runtime: null,
    sizeMb: 18.4,
    updatedAt: iso(2_880),
    enabled: true,
    description: '演示模型记录：覆盖呼叫、水声、碰撞声三类事件的识别流程。',
    origin: 'demo',
  },
  {
    id: 'mdl-a-02',
    kind: 'audio',
    name: '呼叫语音关键词',
    version: 'v0.3.3-demo',
    format: 'ONNX',
    fileState: 'verified',
    loadState: 'unloaded',
    runtime: null,
    sizeMb: 9.2,
    updatedAt: iso(10_080),
    enabled: false,
    description: '演示模型记录：音频输入设备接入后方可启用。',
    origin: 'demo',
  },
]

/* —— 缓存与同步 —— */
export const cacheStatus: CacheStatus = {
  networkState: 'online',
  cachedRecords: 1_286,
  cachedBytes: 195_454_566,
  capacityBytes: 2_147_483_648,
  pendingUpload: 37,
  uploadedToday: 1_249,
  failedCount: 2,
  lastSyncAt: isoSec(126),
  autoResume: true,
  origin: 'demo',
}

export const syncBatches: SyncBatch[] = [
  {
    id: 'batch-2418',
    createdAt: isoSec(126),
    recordCount: 24,
    sizeBytes: 3_774_873,
    state: 'uploaded',
    attempts: 1,
    origin: 'demo',
  },
  {
    id: 'batch-2417',
    createdAt: iso(4),
    recordCount: 18,
    sizeBytes: 2_621_440,
    state: 'uploaded',
    attempts: 1,
    origin: 'demo',
  },
  {
    id: 'batch-2419',
    createdAt: isoSec(48),
    recordCount: 37,
    sizeBytes: 5_347_737,
    state: 'pending',
    attempts: 0,
    origin: 'demo',
  },
  {
    id: 'batch-2415',
    createdAt: iso(38),
    recordCount: 12,
    sizeBytes: 1_887_437,
    state: 'failed',
    attempts: 3,
    error: '上行链路超时（10.4s），已进入自动重试队列',
    origin: 'demo',
  },
  {
    id: 'batch-2414',
    createdAt: iso(52),
    recordCount: 9,
    sizeBytes: 1_153_433,
    state: 'failed',
    attempts: 2,
    error: '服务端返回 503，等待退避重试',
    origin: 'demo',
  },
  {
    id: 'batch-2413',
    createdAt: iso(71),
    recordCount: 31,
    sizeBytes: 4_718_592,
    state: 'uploaded',
    attempts: 1,
    origin: 'demo',
  },
]

/* —— 趋势（24 小时，按 2 小时聚合）—— */
export const trend24h: TrendPoint[] = [
  { label: '00', recognitions: 3, audioEvents: 0 },
  { label: '02', recognitions: 2, audioEvents: 1 },
  { label: '04', recognitions: 4, audioEvents: 0 },
  { label: '06', recognitions: 9, audioEvents: 2 },
  { label: '08', recognitions: 18, audioEvents: 4 },
  { label: '10', recognitions: 24, audioEvents: 6 },
  { label: '12', recognitions: 31, audioEvents: 7 },
  { label: '14', recognitions: 26, audioEvents: 5 },
  { label: '16', recognitions: 22, audioEvents: 4 },
  { label: '18', recognitions: 17, audioEvents: 3 },
  { label: '20', recognitions: 11, audioEvents: 2 },
  { label: '22', recognitions: 6, audioEvents: 1 },
]

export const trend7d: TrendPoint[] = [
  { label: '周一', recognitions: 142, audioEvents: 26 },
  { label: '周二', recognitions: 158, audioEvents: 31 },
  { label: '周三', recognitions: 137, audioEvents: 22 },
  { label: '周四', recognitions: 171, audioEvents: 34 },
  { label: '周五', recognitions: 163, audioEvents: 29 },
  { label: '周六', recognitions: 121, audioEvents: 18 },
  { label: '周日', recognitions: 108, audioEvents: 15 },
]

export const overviewDistribution = [
  { code: 'assist_feeding', name: '协助进食', value: 42 },
  { code: 'assist_drinking', name: '协助饮水', value: 31 },
  { code: 'reposition', name: '体位调整', value: 26 },
  { code: 'call_response', name: '呼叫响应', value: 19 },
]

export const overview: OverviewPayload = {
  metrics: {
    videoOnline: 6,
    videoTotal: 8,
    activeTasks: 6,
    todayRecognitions: 168,
    todayAudioEvents: 27,
    pendingReview: 5,
    systemState: 'running',
    uptimeHours: 612,
    lastEventAt: isoSec(38),
    origin: 'demo',
  },
  trend: trend24h,
  distribution: overviewDistribution,
  recentEvents: recognitionEvents.slice(0, 6),
  sources: videoSources,
  cache: cacheStatus,
}

/* —— 数据延迟工具 —— */
export function withLatency<T>(payload: T, ms = 280): Promise<T> {
  return new Promise((resolve) => setTimeout(() => resolve(payload), ms))
}

export const demoSummary = {
  todayRecognitions: 168,
  todayAudioEvents: 27,
}
