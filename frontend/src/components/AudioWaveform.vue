<script setup lang="ts">
import { computed } from 'vue'
import { cn } from '@/utils/cn'

const props = withDefaults(
  defineProps<{
    bars: number[]
    playing?: boolean
    progress?: number
    variant?: 'light' | 'dark'
    height?: number
    demo?: boolean
  }>(),
  { playing: false, progress: 0, variant: 'light', height: 128, demo: true },
)

const active = computed(() => Math.round(props.bars.length * props.progress))
</script>

<template>
  <div
    class="relative w-full overflow-hidden rounded-sm"
    :class="props.variant === 'dark' ? 'bg-white/[0.04]' : 'bg-surface-muted/70'"
    :style="{ height: `${props.height}px` }"
  >
    <div class="flex h-full w-full items-center gap-[2px] px-3" aria-hidden="true">
      <span
        v-for="(value, index) in props.bars"
        :key="index"
        class="flex-1 rounded-pill transition-all duration-300 ease-out"
        :class="
          cn(
            index <= active
              ? props.variant === 'dark'
                ? 'bg-teal-500/90'
                : 'bg-teal-500/80'
              : props.variant === 'dark'
                ? 'bg-white/12'
                : 'bg-line-strong/70',
          )
        "
        :style="{ height: `${Math.max(6, value * 88)}%` }"
      />
    </div>
    <!-- 播放头 -->
    <div
      v-if="props.playing"
      class="pointer-events-none absolute inset-y-2 w-px bg-brand-500/70 transition-all duration-200"
      :style="{ left: `${props.progress * 100}%` }"
    >
      <span class="absolute -top-0.5 left-1/2 h-1 w-1 -translate-x-1/2 rounded-full bg-brand-500" />
    </div>
    <div
      v-if="props.demo"
      class="pointer-events-none absolute bottom-1.5 right-2 rounded-xs bg-surface/80 px-1.5 py-0.5 text-[10px] text-ink-400 backdrop-blur"
    >
      示例波形 · 演示数据
    </div>
  </div>
</template>
