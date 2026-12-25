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
        <RouterView v-slot="{ Component }">
          <Transition name="page" mode="out-in">
            <component :is="Component" :key="route.path" />
          </Transition>
        </RouterView>
      </main>
    </div>
  </div>
</template>
