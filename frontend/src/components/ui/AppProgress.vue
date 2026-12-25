<script setup lang="ts">
import { computed } from 'vue'
import { cn } from '@/utils/cn'
import type { Tone } from '@/types'

const props = withDefaults(
  defineProps<{
    value: number
    max?: number
    tone?: Tone
    height?: 'xs' | 'sm' | 'md'
    showValue?: boolean
    label?: string
  }>(),
  { max: 100, tone: 'info', height: 'sm', showValue: false },
)

const percent = computed(() => Math.min(100, Math.max(0, (props.value / props.max) * 100)))

const barTone: Record<Tone, string> = {
  ok: 'bg-ok-500',
  warn: 'bg-warn-500',
  danger: 'bg-danger-500',
  idle: 'bg-idle-500',
  info: 'bg-brand-500',
}

const heights = { xs: 'h-1', sm: 'h-1.5', md: 'h-2' }
</script>

<template>
  <div class="w-full">
    <div v-if="props.label || props.showValue" class="mb-1.5 flex items-baseline justify-between">
      <span v-if="props.label" class="text-xs text-ink-500">{{ props.label }}</span>
      <span v-if="props.showValue" class="tnum text-xs font-medium text-ink-700">
        {{ Math.round(props.value) }}{{ props.max === 100 ? '%' : '' }}
      </span>
    </div>
    <div :class="cn('w-full overflow-hidden rounded-pill bg-inset', heights[props.height])">
      <div
        class="h-full rounded-pill transition-all duration-500 ease-out"
        :class="barTone[props.tone]"
        :style="{ width: `${percent}%` }"
      />
    </div>
  </div>
</template>
