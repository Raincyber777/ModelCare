import type { DeviceStatus, RecognitionStatus, Tone } from '@/types'

interface StatusMeta {
  label: string
  tone: Tone
}

export const deviceStatusMeta: Record<DeviceStatus, StatusMeta> = {
  online: { label: '在线', tone: 'ok' },
  degraded: { label: '信号劣化', tone: 'warn' },
  connecting: { label: '连接中', tone: 'info' },
  offline: { label: '离线', tone: 'danger' },
}

/** 设备状态在暗色面板上的文字亮色（-300 亮色白天/夜间一致），避免状态标签呈灰色难以辨认 */
export const statusTextClass: Record<DeviceStatus, string> = {
  online: 'text-ok-300',
  degraded: 'text-warn-300',
  connecting: 'text-brand-300',
  offline: 'text-danger-300',
}

export const recognitionStatusMeta: Record<RecognitionStatus, StatusMeta> = {
  confirmed: { label: '已确认', tone: 'ok' },
  review: { label: '待复核', tone: 'warn' },
  invalid: { label: '已排除', tone: 'idle' },
  processing: { label: '识别中', tone: 'info' },
}

export const audioTypeLabel: Record<string, string> = {
  call: '呼叫',
  water: '水声',
  impact: '碰撞声',
}

export const loadStateMeta: Record<string, StatusMeta> = {
  loaded: { label: '已加载', tone: 'ok' },
  unloaded: { label: '未加载', tone: 'idle' },
  failed: { label: '加载失败', tone: 'danger' },
}

export const syncStateMeta: Record<string, StatusMeta> = {
  uploaded: { label: '已上传', tone: 'ok' },
  pending: { label: '待上传', tone: 'warn' },
  failed: { label: '失败', tone: 'danger' },
}

/** 语气色到具体 class 的映射，保证全站语义一致 */
export const toneClass: Record<Tone, { text: string; bg: string; border: string; dot: string; soft: string }> = {
  ok: {
    text: 'text-ok-600',
    bg: 'bg-ok-100',
    border: 'border-ok-500/25',
    dot: 'bg-ok-500',
    soft: 'text-ok-600 bg-ok-100',
  },
  warn: {
    text: 'text-warn-600',
    bg: 'bg-warn-100',
    border: 'border-warn-500/25',
    dot: 'bg-warn-500',
    soft: 'text-warn-600 bg-warn-100',
  },
  danger: {
    text: 'text-danger-600',
    bg: 'bg-danger-100',
    border: 'border-danger-500/25',
    dot: 'bg-danger-500',
    soft: 'text-danger-600 bg-danger-100',
  },
  idle: {
    text: 'text-ink-500',
    bg: 'bg-idle-100',
    border: 'border-idle-500/20',
    dot: 'bg-idle-500',
    soft: 'text-ink-500 bg-idle-100',
  },
  info: {
    text: 'text-brand-600',
    bg: 'bg-brand-50',
    border: 'border-brand-500/25',
    dot: 'bg-brand-500',
    soft: 'text-brand-600 bg-brand-50',
  },
}
