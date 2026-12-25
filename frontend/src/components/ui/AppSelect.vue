<script setup lang="ts">
import { ChevronDown } from 'lucide-vue-next'
import { cn } from '@/utils/cn'

export interface SelectOption {
  label: string
  value: string
  disabled?: boolean
}

const model = defineModel<string>({ default: '' })

const props = withDefaults(
  defineProps<{
    options: SelectOption[]
    placeholder?: string
    disabled?: boolean
    size?: 'sm' | 'md'
    invalid?: boolean
    ariaLabel?: string
  }>(),
  { placeholder: '请选择', disabled: false, size: 'md', invalid: false },
)

const heights = { sm: 'h-8 text-sm', md: 'h-9 text-base' }
</script>

<template>
  <div class="relative w-full">
    <select
      v-model="model"
      :disabled="props.disabled"
      :aria-label="props.ariaLabel"
      :class="
        cn(
          'w-full appearance-none rounded-sm border bg-surface pl-3 pr-8 text-ink-900 transition-all duration-150 ease-out',
          heights[props.size],
          props.invalid ? 'border-danger-500' : 'border-line hover:border-line-strong',
          'focus:border-brand-500 focus:outline-none focus:ring-[3px] focus:ring-brand-500/12',
          props.disabled && 'cursor-not-allowed bg-surface-muted text-ink-400',
          !model && 'text-ink-400',
        )
      "
    >
      <option value="" disabled>{{ props.placeholder }}</option>
      <option v-for="opt in props.options" :key="opt.value" :value="opt.value" :disabled="opt.disabled">
        {{ opt.label }}
      </option>
    </select>
    <ChevronDown
      class="pointer-events-none absolute right-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-ink-400"
    />
  </div>
</template>
