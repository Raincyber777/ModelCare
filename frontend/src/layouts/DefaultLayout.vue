<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useUiStore } from '@/stores/ui'
import AppSidebar from './AppSidebar.vue'
import AppHeader from './AppHeader.vue'

const ui = useUiStore()
const route = useRoute()

const offset = computed(() => (ui.sidebarCollapsed ? 'lg:pl-[76px]' : 'lg:pl-[250px]'))
</script>

<template>
  <div class="min-h-screen bg-canvas">
    <AppSidebar />
    <div class="flex min-h-screen flex-col transition-[padding] duration-[280ms] ease-out" :class="offset">
      <AppHeader />
      <main class="relative flex-1 px-4 py-5 lg:px-7 lg:py-6">
        <!-- 卡片堆叠容器：顶部露出两条静态页缘，页面本体是一张大卡片 -->
        <div class="relative min-h-[calc(100vh-150px)] pt-2.5">
          <div class="pointer-events-none absolute inset-x-10 top-0 h-3 rounded-t-xl border-x border-t border-line bg-surface-muted" />
          <div class="pointer-events-none absolute inset-x-4 top-1 h-2.5 rounded-t-xl border-x border-t border-line bg-surface" />
          <RouterView v-slot="{ Component }">
            <Transition name="deck">
              <div
                :key="route.path"
                class="page-card relative rounded-xl border border-line bg-surface p-4 shadow-lg lg:p-6"
              >
                <component :is="Component" />
              </div>
            </Transition>
          </RouterView>
        </div>
      </main>
    </div>
  </div>
</template>

<style scoped>
/* 页面卡片堆叠过渡：跳转时新页卡片从堆叠中向前移（上浮放大、压在上层），
   旧页卡片向后退（缩小下沉、淡出），无需 KeepAlive，离开时组件照常卸载清理定时器。 */
.deck-enter-active {
  transition:
    transform 0.34s cubic-bezier(0.22, 1, 0.36, 1),
    opacity 0.26s ease;
  z-index: 2;
}
.deck-leave-active {
  transition:
    transform 0.3s cubic-bezier(0.4, 0, 1, 1),
    opacity 0.22s ease;
  position: absolute;
  inset: 0;
  z-index: 1;
}
.deck-enter-from {
  opacity: 0;
  transform: translateY(16px) scale(0.972);
}
.deck-leave-to {
  opacity: 0;
  transform: translateY(-14px) scale(0.978);
}
</style>
