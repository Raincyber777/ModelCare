/** 时间、时长、容量等展示格式化工具 */

const pad = (n: number) => String(n).padStart(2, '0')

export function formatTime(iso: string | null, withSeconds = false): string {
  if (!iso) return '—'
  const d = new Date(iso)
  const base = `${pad(d.getHours())}:${pad(d.getMinutes())}`
  return withSeconds ? `${base}:${pad(d.getSeconds())}` : base
}

export function formatDate(iso: string | null): string {
  if (!iso) return '—'
  const d = new Date(iso)
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
}

export function formatDateTime(iso: string | null): string {
  if (!iso) return '—'
  return `${formatDate(iso)} ${formatTime(iso, true)}`
}

export function formatDayLabel(iso: string): string {
  const d = new Date(iso)
  const today = new Date()
  const yesterday = new Date()
  yesterday.setDate(today.getDate() - 1)
  const same = (a: Date, b: Date) =>
    a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate()
  if (same(d, today)) return '今天'
  if (same(d, yesterday)) return '昨天'
  return `${pad(d.getMonth() + 1)} 月 ${pad(d.getDate())} 日`
}

export function formatDuration(sec: number | null): string {
  if (sec === null || sec === undefined) return '进行中'
  if (sec < 60) return `${sec} 秒`
  const m = Math.floor(sec / 60)
  const s = sec % 60
  if (m < 60) return s === 0 ? `${m} 分钟` : `${m} 分 ${s} 秒`
  const h = Math.floor(m / 60)
  return `${h} 小时 ${m % 60} 分`
}

export function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`
  const units = ['KB', 'MB', 'GB', 'TB']
  let value = bytes / 1024
  let i = 0
  while (value >= 1024 && i < units.length - 1) {
    value /= 1024
    i += 1
  }
  return `${value.toFixed(value >= 100 ? 0 : 1)} ${units[i]}`
}

export function formatRelative(iso: string | null): string {
  if (!iso) return '—'
  const diff = Date.now() - new Date(iso).getTime()
  const min = Math.floor(diff / 60000)
  if (min < 1) return '刚刚'
  if (min < 60) return `${min} 分钟前`
  const hour = Math.floor(min / 60)
  if (hour < 24) return `${hour} 小时前`
  return `${Math.floor(hour / 24)} 天前`
}

export function formatPercent(value: number | null, digits = 0): string {
  if (value === null || value === undefined) return '—'
  return `${value.toFixed(digits)}%`
}

/** RTSP 地址脱敏：隐藏账号密码与主机细节，仅展示末段流路径 */
export function maskRtsp(rtsp: string): string {
  try {
    const url = new URL(rtsp)
    const tail = url.pathname.split('/').filter(Boolean).pop() ?? 'stream'
    return `${url.protocol}//••••:••••@${url.hostname.replace(/^\d+\.\d+/, '•••.•••')}:••••/…/${tail}`
  } catch {
    return '••••••••'
  }
}

export function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value))
}
