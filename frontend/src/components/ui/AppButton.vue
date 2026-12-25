<script setup lang="ts">
import { Loader2 } from 'lucide-vue-next'
import { cn } from '@/utils/cn'

type Variant = 'primary' | 'secondary' | 'ghost' | 'subtle' | 'danger' | 'link'
type Size = 'sm' | 'md' | 'icon'

const props = withDefaults(
  defineProps<{
    variant?: Variant
    size?: Size
    loading?: boolean
    disabled?: boolean
    type?: 'button' | 'submit' | 'reset'
    block?: boolean
  }>(),
  { variant: 'secondary', size: 'md', loading: false, disabled: false, type: 'button', block: false },
)

const variants: Record<Variant, string> = {
  primary:
    'bg-brand-800 text-white shadow-xs hover:bg-brand-700 active:bg-brand-900 border border-brand-800',
  secondary:
    'border border-line bg-surface text-ink-800 hover:border-line-strong hover:bg-surface-muted/70 active:bg-inset',
  ghost: 'text-ink-600 hover:bg-inset/70 hover:text-ink-900 border border-transparent',
  subtle: 'bg-brand-50 text-brand-700 hover:bg-brand-100 border border-brand-100/60',
  danger: 'bg-danger-500 text-white hover:bg-danger-600 border border-danger-500',
  link: 'text-brand-600 hover:text-brand-700 underline-offset-4 hover:underline px-0',
}

const sizes: Record<Size, string> = {
  sm: 'h-8 px-3 text-sm',
  md: 'h-9 px-3.5 text-base',
  icon: 'h-9 w-9',
}
</script>

<template>
  <button
    :type="props.type"
    :disabled="props.disabled || props.loading"
    :class="
      cn(
        'inline-flex select-none items-center justify-center gap-2 whitespace-nowrap rounded-sm font-medium transition-all duration-150 ease-out active:translate-y-px disabled:pointer-events-none disabled:opacity-45',
        variants[props.variant],
        props.size === 'icon' ? sizes.icon : sizes[props.size],
        props.block && 'w-full',
      )
    "
  >
    <Loader2 v-if="props.loading" class="h-4 w-4 animate-spin" />
    <slot v-else name="icon" />
    <slot />
  </button>
</template>
