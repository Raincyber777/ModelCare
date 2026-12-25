/** 时间范围选择器的预设与工具 */

export type RangePreset = 'today' | '24h' | '7d' | '30d' | 'custom'

export interface TimeRange {
  preset: RangePreset
  from: string
  to: string
}

export const rangePresets: { value: RangePreset; label: string }[] = [
  { value: 'today', label: '今天' },
  { value: '24h', label: '近 24 小时' },
  { value: '7d', label: '近 7 天' },
  { value: '30d', label: '近 30 天' },
]

export function presetRange(preset: RangePreset): TimeRange {
  const now = new Date()
  const to = now.toISOString()
  if (preset === 'today') {
    const start = new Date(now)
    start.setHours(0, 0, 0, 0)
    return { preset, from: start.toISOString(), to }
  }
  if (preset === '7d') {
    const start = new Date(now.getTime() - 7 * 86_400_000)
    return { preset, from: start.toISOString(), to }
  }
  if (preset === '30d') {
    const start = new Date(now.getTime() - 30 * 86_400_000)
    return { preset, from: start.toISOString(), to }
  }
  if (preset === '24h') {
    return { preset, from: new Date(now.getTime() - 86_400_000).toISOString(), to }
  }
  return { preset: 'custom', from: '', to: '' }
}

export function rangeLabel(range: TimeRange): string {
  const found = rangePresets.find((p) => p.value === range.preset)
  if (found) return found.label
  if (!range.from) return '自定义范围'
  const fmt = (iso: string) => {
    const d = new Date(iso)
    return `${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
  }
  return `${fmt(range.from)} → ${fmt(range.to)}`
}

/** 将 ISO 转为 datetime-local 需要的本地格式 */
export function toLocalInput(iso: string): string {
  if (!iso) return ''
  const d = new Date(iso)
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}
