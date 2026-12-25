<script setup lang="ts">
import { cn } from '@/utils/cn'

withDefaults(
  defineProps<{
    tone?: 'neutral' | 'brand' | 'teal' | 'ok' | 'warn' | 'danger'
    mono?: boolean
  }>(),
  { tone: 'neutral', mono: false },
)

const tones = {
  neutral: 'bg-inset text-ink-600 border-line/60',
  brand: 'bg-brand-50 text-brand-700 border-brand-100',
  teal: 'bg-teal-100 text-teal-600 border-teal-500/20',
  ok: 'bg-ok-100 text-ok-600 border-ok-500/20',
  warn: 'bg-warn-100 text-warn-600 border-warn-500/20',
  danger: 'bg-danger-100 text-danger-600 border-danger-500/20',
}
</script>

<template>
  <span
    :class="
      cn(
        'inline-flex items-center gap-1 rounded-xs border px-1.5 py-0.5 text-xs font-medium leading-4',
        tones[tone],
        mono && 'font-mono tracking-tight',
      )
    "
  >
    <slot />
  </span>
</template>
