<script setup lang="ts">
import { onBeforeUnmount, watch } from 'vue'
import { X } from 'lucide-vue-next'
import { cn } from '@/utils/cn'

const open = defineModel<boolean>('open', { default: false })

const props = withDefaults(
  defineProps<{
    title: string
    description?: string
    size?: 'sm' | 'md' | 'lg'
  }>(),
  { size: 'md' },
)

const widths = { sm: 'max-w-[400px]', md: 'max-w-[520px]', lg: 'max-w-[720px]' }

function onKey(event: KeyboardEvent) {
  if (event.key === 'Escape') open.value = false
}

watch(open, (value) => {
  document.body.style.overflow = value ? 'hidden' : ''
  if (value) window.addEventListener('keydown', onKey)
  else window.removeEventListener('keydown', onKey)
})

onBeforeUnmount(() => {
  document.body.style.overflow = ''
  window.removeEventListener('keydown', onKey)
})
</script>

<template>
  <Teleport to="body">
    <Transition name="modal">
      <div
        v-if="open"
        class="fixed inset-0 z-[80] flex items-start justify-center overflow-y-auto bg-brand-900/38 px-4 py-[8vh] backdrop-blur-[3px]"
        @mousedown.self="open = false"
      >
        <div
          :class="
            cn(
              'w-full animate-fade-up rounded-lg border border-line bg-surface shadow-lg',
              widths[props.size],
            )
          "
          role="dialog"
          aria-modal="true"
        >
          <header class="flex items-start justify-between gap-6 border-b border-line/80 px-5 py-4">
            <div class="min-w-0">
              <h3 class="text-md font-semibold text-ink-900">{{ props.title }}</h3>
              <p v-if="props.description" class="mt-1 text-sm text-ink-500">{{ props.description }}</p>
            </div>
            <button
              class="-mr-1 rounded-sm p-1.5 text-ink-400 transition-colors hover:bg-inset hover:text-ink-800"
              aria-label="关闭"
              @click="open = false"
            >
              <X class="h-4 w-4" />
            </button>
          </header>
          <div class="px-5 py-4">
            <slot />
          </div>
          <footer
            v-if="$slots.footer"
            class="flex items-center justify-end gap-2 border-t border-line/80 bg-surface-muted/50 px-5 py-3"
          >
            <slot name="footer" />
          </footer>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.22s var(--ease-out);
}
.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}
</style>
