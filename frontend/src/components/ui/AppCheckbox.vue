<script setup lang="ts">
import { Check } from 'lucide-vue-next'
import { cn } from '@/utils/cn'

const model = defineModel<boolean>({ default: false })

const props = withDefaults(defineProps<{ disabled?: boolean; label?: string }>(), { disabled: false })
</script>

<template>
  <label class="inline-flex cursor-pointer select-none items-center gap-2" :class="props.disabled && 'cursor-not-allowed opacity-50'">
    <button
      type="button"
      role="checkbox"
      :aria-checked="model"
      :aria-label="props.label"
      :disabled="props.disabled"
      :class="
        cn(
          'flex h-4 w-4 items-center justify-center rounded-xs border transition-all duration-150',
          model ? 'border-brand-700 bg-brand-700 text-white' : 'border-line-strong bg-surface hover:border-ink-400',
        )
      "
      @click="model = !model"
    >
      <Check v-if="model" class="h-3 w-3" :stroke-width="3" />
    </button>
    <span class="text-sm text-ink-600"><slot /></span>
  </label>
</template>
