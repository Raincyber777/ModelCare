<script setup lang="ts">
import { computed } from 'vue'
import { AudioLines, Clock3, MapPin } from 'lucide-vue-next'
import type { RecognitionEvent } from '@/types'
import { formatDuration, formatTime } from '@/utils/format'
import { recognitionStatusMeta } from '@/utils/status'
import { categoryPalette } from '@/utils/category'
import StatusIndicator from './StatusIndicator.vue'
import DemoBadge from './DemoBadge.vue'

const props = withDefaults(
  defineProps<{
    event: RecognitionEvent
    compact?: boolean
    showSource?: boolean
    showStatus?: boolean
    live?: boolean
  }>(),
  { compact: false, showSource: true, showStatus: true, live: false },
)

const emit = defineEmits<{ select: [event: RecognitionEvent] }>()

const meta = computed(() => recognitionStatusMeta[props.event.status])
const palette = computed(() => categoryPalette(props.event.categoryCode))
const confidenceTone = computed(() => {
  if (props.event.confidence >= 0.9) return 'bg-ok-500'
  if (props.event.confidence >= 0.8) return 'bg-teal-500'
  if (props.event.confidence >= 0.7) return 'bg-warn-500'
  return 'bg-danger-500'
})
</script>

<template>
  <button
    type="button"
    class="group flex w-full items-start gap-3 rounded-md px-2.5 text-left transition-colors hover:bg-brand-50/60"
    :class="props.compact ? 'py-2' : 'py-3'"
    @click="emit('select', props.event)"
  >
    <span class="mt-1 h-8 w-[3px] shrink-0 rounded-pill" :class="palette.bar" />
    <span class="min-w-0 flex-1">
      <span class="flex items-start justify-between gap-2">
        <span class="flex items-center gap-1.5 truncate text-sm font-medium text-ink-900">
          {{ props.event.categoryName }}
          <span v-if="props.live" class="h-1.5 w-1.5 animate-pulse-dot rounded-full bg-teal-500" />
        </span>
        <span class="tnum shrink-0 text-xs text-ink-400">{{ formatTime(props.event.startedAt, true) }}</span>
      </span>

      <span v-if="props.showSource" class="mt-1 flex items-center gap-1.5 text-xs text-ink-500">
        <MapPin class="h-3 w-3 shrink-0 text-ink-300" />
        <span class="truncate">{{ props.event.sourceName }}</span>
        <span class="text-ink-300">·</span>
        <Clock3 class="h-3 w-3 shrink-0 text-ink-300" />
        <span class="tnum shrink-0">{{ formatDuration(props.event.durationSec) }}</span>
      </span>

      <span class="mt-1.5 flex items-center gap-2">
        <span class="h-1 w-16 overflow-hidden rounded-pill bg-inset">
          <span
            class="block h-full rounded-pill transition-all duration-500"
            :class="confidenceTone"
            :style="{ width: `${props.event.confidence * 100}%` }"
          />
        </span>
        <span class="tnum text-xs font-medium text-ink-700">
          {{ (props.event.confidence * 100).toFixed(0) }}%
        </span>
        <span
          v-if="props.event.audioEventIds.length"
          class="inline-flex items-center gap-1 rounded-xs bg-teal-100/70 px-1 py-0.5 text-[10px] text-teal-600"
        >
          <AudioLines class="h-2.5 w-2.5" />
          关联音频
        </span>
        <span class="ml-auto flex items-center gap-1.5">
          <DemoBadge v-if="props.event.origin === 'demo'" :icon="false" />
          <StatusIndicator v-if="props.showStatus" :tone="meta.tone" :label="meta.label" size="sm" />
        </span>
      </span>
    </span>
  </button>
</template>
