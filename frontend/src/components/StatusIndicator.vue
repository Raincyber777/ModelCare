<script setup lang="ts">
import { computed } from 'vue'
import { toneClass } from '@/utils/status'
import type { Tone } from '@/types'

const props = withDefaults(
  defineProps<{
    tone?: Tone
    label: string
    pulse?: boolean
    variant?: 'dot' | 'pill' | 'plain'
    size?: 'sm' | 'md'
  }>(),
  { tone: 'idle', pulse: false, variant: 'dot', size: 'md' },
)

const cls = computed(() => toneClass[props.tone])
</script>

<template>
  <span
    v-if="props.variant === 'dot'"
    class="inline-flex items-center gap-1.5 whitespace-nowrap"
    :class="[cls.text, props.size === 'sm' ? 'text-xs' : 'text-sm']"
  >
    <span class="relative flex h-1.5 w-1.5">
      <span
        v-if="props.pulse"
        class="absolute inline-flex h-full w-full animate-ping rounded-full opacity-60"
        :class="cls.dot"
      />
      <span class="relative inline-flex h-1.5 w-1.5 rounded-full" :class="cls.dot" />
    </span>
    {{ props.label }}
  </span>
  <span
    v-else-if="props.variant === 'pill'"
    class="inline-flex items-center gap-1.5 rounded-pill border px-2 py-0.5 text-xs font-medium"
    :class="[cls.soft, cls.border]"
  >
    <span class="h-1.5 w-1.5 rounded-full" :class="cls.dot" />
    {{ props.label }}
  </span>
  <span
    v-else
    class="inline-flex items-center gap-1.5 rounded-xs px-1.5 py-0.5 text-xs font-medium"
    :class="[cls.soft]"
  >
    {{ props.label }}
  </span>
</template>
