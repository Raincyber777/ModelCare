<script setup lang="ts">
import { cn } from '@/utils/cn'

export interface SegmentOption {
  label: string
  value: string
}

const model = defineModel<string>({ default: '' })

const props = withDefaults(
  defineProps<{
    options: SegmentOption[]
    size?: 'sm' | 'md'
    tone?: 'light' | 'dark'
  }>(),
  { size: 'md', tone: 'light' },
)
</script>

<template>
  <div
    :class="
      cn(
        'inline-flex items-center gap-0.5 rounded-sm p-0.5',
        props.tone === 'dark' ? 'bg-white/[0.06]' : 'bg-inset/80',
      )
    "
    role="tablist"
  >
    <button
      v-for="option in props.options"
      :key="option.value"
      type="button"
      role="tab"
      :aria-selected="model === option.value"
      :class="
        cn(
          'rounded-xs font-medium transition-all duration-200 ease-out',
          props.size === 'sm' ? 'h-7 px-2.5 text-xs' : 'h-8 px-3 text-sm',
          model === option.value
            ? props.tone === 'dark'
              ? 'bg-white/14 text-white shadow-xs'
              : 'bg-surface text-ink-900 shadow-xs'
            : props.tone === 'dark'
              ? 'text-shell-dim hover:text-white'
              : 'text-ink-500 hover:text-ink-800',
        )
      "
      @click="model = option.value"
    >
      {{ option.label }}
    </button>
  </div>
</template>
