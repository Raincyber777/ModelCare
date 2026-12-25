<script setup lang="ts">
import { computed } from 'vue'
import { AlertTriangle, CheckCircle2, Info, XCircle, X } from 'lucide-vue-next'
import { useUiStore } from '@/stores/ui'
import type { Tone } from '@/types'

const ui = useUiStore()

const icons = { ok: CheckCircle2, warn: AlertTriangle, danger: XCircle, info: Info, idle: Info }
const accents: Record<Tone, string> = {
  ok: 'text-ok-500',
  warn: 'text-warn-500',
  danger: 'text-danger-500',
  info: 'text-brand-500',
  idle: 'text-ink-400',
}

const items = computed(() => ui.toasts)
</script>

<template>
  <Teleport to="body">
    <div class="pointer-events-none fixed bottom-5 right-5 z-[90] flex w-[340px] flex-col gap-2">
      <TransitionGroup name="toast">
        <div
          v-for="toast in items"
          :key="toast.id"
          class="pointer-events-auto flex items-start gap-3 rounded-md border border-line bg-surface px-3.5 py-3 shadow-md"
        >
          <component :is="icons[toast.tone]" class="mt-0.5 h-4 w-4 shrink-0" :class="accents[toast.tone]" />
          <div class="min-w-0 flex-1">
            <p class="text-sm font-medium text-ink-900">{{ toast.title }}</p>
            <p v-if="toast.description" class="mt-0.5 text-xs leading-5 text-ink-500">
              {{ toast.description }}
            </p>
          </div>
          <button
            class="rounded-xs p-1 text-ink-300 transition-colors hover:text-ink-700"
            aria-label="关闭提示"
            @click="ui.dismiss(toast.id)"
          >
            <X class="h-3.5 w-3.5" />
          </button>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<style scoped>
.toast-enter-active {
  transition: all 0.28s var(--ease-out);
}
.toast-leave-active {
  transition: all 0.18s var(--ease-in-out);
}
.toast-enter-from {
  opacity: 0;
  transform: translateY(12px) scale(0.98);
}
.toast-leave-to {
  opacity: 0;
  transform: translateX(20px);
}
.toast-move {
  transition: transform 0.24s var(--ease-out);
}
</style>
