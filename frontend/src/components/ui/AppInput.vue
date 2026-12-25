<script setup lang="ts">
import { ref } from 'vue'
import { Eye, EyeOff } from 'lucide-vue-next'
import { cn } from '@/utils/cn'

const model = defineModel<string>({ default: '' })

const props = withDefaults(
  defineProps<{
    type?: string
    id?: string
    placeholder?: string
    invalid?: boolean
    disabled?: boolean
    prefixIcon?: boolean
    suffixIcon?: boolean
    size?: 'sm' | 'md' | 'lg'
    autocomplete?: string
    inputmode?: 'text' | 'numeric' | 'decimal' | 'search'
  }>(),
  { type: 'text', invalid: false, disabled: false, size: 'md', prefixIcon: false, suffixIcon: false },
)

const revealed = ref(false)
const isPassword = props.type === 'password'
const inputType = isPassword && revealed.value ? 'text' : props.type

const heights = { sm: 'h-8 text-sm', md: 'h-9 text-base', lg: 'h-11 text-md' }
</script>

<template>
  <div class="relative w-full">
    <span
      v-if="props.prefixIcon"
      class="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-ink-400"
    >
      <slot name="prefix" />
    </span>
    <input
      :id="props.id"
      v-model="model"
      :type="inputType"
      :placeholder="props.placeholder"
      :disabled="props.disabled"
      :autocomplete="props.autocomplete"
      :inputmode="props.inputmode"
      :class="
        cn(
          'w-full rounded-sm border bg-surface text-ink-900 transition-all duration-150 ease-out placeholder:text-ink-300',
          heights[props.size],
          props.prefixIcon ? 'pl-9' : 'pl-3',
          isPassword || props.suffixIcon ? 'pr-10' : 'pr-3',
          props.invalid
            ? 'border-danger-500 focus:border-danger-500 focus:outline-none focus:ring-[3px] focus:ring-danger-500/15'
            : 'border-line hover:border-line-strong focus:border-brand-500 focus:bg-white focus:outline-none focus:ring-[3px] focus:ring-brand-500/12',
          props.disabled && 'cursor-not-allowed bg-surface-muted text-ink-400',
        )
      "
    />
    <button
      v-if="isPassword"
      type="button"
      tabindex="-1"
      class="absolute right-1.5 top-1/2 -translate-y-1/2 rounded-xs p-1.5 text-ink-400 transition-colors hover:text-ink-700"
      @click="revealed = !revealed"
    >
      <EyeOff v-if="revealed" class="h-4 w-4" />
      <Eye v-else class="h-4 w-4" />
    </button>
    <span v-else-if="props.suffixIcon" class="absolute right-3 top-1/2 -translate-y-1/2 text-ink-400">
      <slot name="suffix" />
    </span>
  </div>
</template>
