<script setup lang="ts">
import { onBeforeUnmount, watch } from 'vue'
import { X } from 'lucide-vue-next'

const open = defineModel<boolean>('open', { default: false })

const props = withDefaults(
  defineProps<{
    title: string
    subtitle?: string
    width?: 'md' | 'lg'
  }>(),
  { width: 'md' },
)

const widths = { md: 'w-[480px]', lg: 'w-[640px]' }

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
    <Transition name="drawer-fade">
      <div v-if="open" class="fixed inset-0 z-[70] bg-brand-900/30 backdrop-blur-[2px]" @click="open = false" />
    </Transition>
    <Transition name="drawer">
      <aside
        v-if="open"
        class="fixed inset-y-0 right-0 z-[71] flex max-w-[92vw] flex-col border-l border-line bg-surface shadow-lg"
        :class="widths[props.width]"
        role="dialog"
        aria-modal="true"
      >
        <header class="flex items-start justify-between gap-4 border-b border-line px-5 py-4">
          <div class="min-w-0">
            <h2 class="truncate text-lg font-semibold text-ink-900">{{ props.title }}</h2>
            <p v-if="props.subtitle" class="mt-0.5 text-sm text-ink-500">{{ props.subtitle }}</p>
          </div>
          <button
            class="rounded-sm p-1.5 text-ink-400 transition-colors hover:bg-inset hover:text-ink-800"
            aria-label="关闭"
            @click="open = false"
          >
            <X class="h-4 w-4" />
          </button>
        </header>
        <div class="flex-1 overflow-y-auto px-5 py-5">
          <slot />
        </div>
        <footer v-if="$slots.footer" class="border-t border-line bg-surface-muted/50 px-5 py-3">
          <slot name="footer" />
        </footer>
      </aside>
    </Transition>
  </Teleport>
</template>

<style scoped>
.drawer-enter-active,
.drawer-leave-active {
  transition: transform 0.3s var(--ease-out);
}
.drawer-enter-from,
.drawer-leave-to {
  transform: translateX(100%);
}
.drawer-fade-enter-active,
.drawer-fade-leave-active {
  transition: opacity 0.24s var(--ease-out);
}
.drawer-fade-enter-from,
.drawer-fade-leave-to {
  opacity: 0;
}
</style>
