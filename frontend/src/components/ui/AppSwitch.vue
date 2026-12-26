<script setup lang="ts">
import { cn } from '@/utils/cn'

const model = defineModel<boolean>({ default: false })

const props = withDefaults(
  defineProps<{
    disabled?: boolean
    size?: 'sm' | 'md'
    label?: string
  }>(),
  { disabled: false, size: 'md' },
)

const dims = {
  sm: { track: 'h-4 w-7', thumb: 'h-3 w-3', shift: 'translate-x-3' },
  md: { track: 'h-5 w-9', thumb: 'h-4 w-4', shift: 'translate-x-4' },
}
</script>

<template>
  <button
    type="button"
    role="switch"
    :aria-checked="model"
    :aria-label="props.label"
    :disabled="props.disabled"
    :class="
      cn(
        'relative inline-flex shrink-0 items-center rounded-pill border transition-colors duration-200 ease-out',
        'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-500/35 focus-visible:ring-offset-1',
        'disabled:cursor-not-allowed disabled:opacity-45',
        dims[props.size].track,
        model ? 'border-brand-700 bg-brand-700' : 'border-line-strong bg-line-strong/70',
      )
    "
    @click="model = !model"
  >
    <span
      :class="
        cn(
          'pointer-events-none inline-block transform rounded-full bg-white shadow-[0_1px_2px_rgba(14,36,54,0.28)] transition-transform duration-200 ease-out',
          dims[props.size].thumb,
          model ? dims[props.size].shift : 'translate-x-0.5',
        )
      "
    />
  </button>
</template>
