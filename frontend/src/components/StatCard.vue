<script setup lang="ts">
import { computed } from 'vue'
import { ArrowDownRight, ArrowUpRight } from 'lucide-vue-next'
import { cn } from '@/utils/cn'

const props = withDefaults(
  defineProps<{
    label: string
    value: string | number
    unit?: string
    delta?: number | null
    deltaLabel?: string
    tone?: 'default' | 'ok' | 'warn' | 'danger'
    compact?: boolean
  }>(),
  { tone: 'default', compact: false, delta: null },
)

const valueTone = computed(
  () =>
    ({
      default: 'text-ink-900',
      ok: 'text-ok-600',
      warn: 'text-warn-600',
      danger: 'text-danger-600',
    })[props.tone],
)
</script>

<template>
  <div class="flex flex-col gap-1">
    <div class="flex items-baseline justify-between gap-3">
      <span class="text-xs text-ink-500">{{ label }}</span>
      <span
        v-if="delta !== null"
        :class="
          cn(
            'inline-flex items-center gap-0.5 text-xs font-medium',
            delta >= 0 ? 'text-ok-600' : 'text-danger-600',
          )
        "
      >
        <ArrowUpRight v-if="delta >= 0" class="h-3 w-3" />
        <ArrowDownRight v-else class="h-3 w-3" />
        {{ Math.abs(delta) }}{{ deltaLabel ?? '%' }}
      </span>
    </div>
    <div class="flex items-baseline gap-1.5">
      <span
        :class="
          cn(
            'tnum font-semibold leading-none tracking-tight',
            compact ? 'text-xl' : 'text-3xl',
            valueTone,
          )
        "
      >
        {{ value }}
      </span>
      <span v-if="unit" class="text-xs text-ink-400">{{ unit }}</span>
    </div>
    <slot />
  </div>
</template>
