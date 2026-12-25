<script setup lang="ts">
import { RotateCcw } from 'lucide-vue-next'

withDefaults(
  defineProps<{
    hint?: string
    showReset?: boolean
    sticky?: boolean
  }>(),
  { showReset: true, sticky: false },
)

const emit = defineEmits<{ reset: [] }>()
</script>

<template>
  <div
    class="flex flex-wrap items-center gap-2 rounded-md border border-line bg-surface px-3 py-2.5 shadow-xs"
    :class="sticky && 'sticky top-[70px] z-10 backdrop-blur'"
  >
    <div v-if="$slots.search" class="min-w-[200px] flex-1 sm:max-w-[280px]">
      <slot name="search" />
    </div>
    <div class="flex flex-1 flex-wrap items-center gap-2">
      <slot />
    </div>
    <div class="flex items-center gap-2">
      <span v-if="hint" class="tnum hidden text-xs text-ink-400 md:inline">{{ hint }}</span>
      <slot name="actions" />
      <button
        v-if="showReset"
        class="inline-flex items-center gap-1 rounded-xs px-2 py-1 text-xs text-ink-500 transition-colors hover:bg-inset hover:text-ink-800"
        @click="emit('reset')"
      >
        <RotateCcw class="h-3 w-3" />
        重置
      </button>
    </div>
  </div>
</template>
