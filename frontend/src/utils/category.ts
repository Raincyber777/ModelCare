import type { BehaviorCategory } from '@/types'

/** 行为类别的视觉标识：仅用于区分，不代表严重程度 */
const palette: Record<string, { bar: string; soft: string; text: string }> = {
  assist_feeding: { bar: 'bg-brand-600', soft: 'bg-brand-50', text: 'text-brand-700' },
  assist_drinking: { bar: 'bg-teal-500', soft: 'bg-teal-100', text: 'text-teal-600' },
  reposition: { bar: 'bg-warn-500', soft: 'bg-warn-100', text: 'text-warn-600' },
  call_response: { bar: 'bg-ink-400', soft: 'bg-idle-100', text: 'text-ink-600' },
}

export function categoryPalette(code: string) {
  return palette[code] ?? { bar: 'bg-ink-300', soft: 'bg-surface-muted', text: 'text-ink-500' }
}

export const configuredCategories = (list: BehaviorCategory[]) =>
  list.filter((c) => c.state === 'configured')
