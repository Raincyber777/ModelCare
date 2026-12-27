<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import {
  AudioLines,
  Blocks,
  CloudUpload,
  LayoutDashboard,
  MonitorPlay,
  PanelLeftClose,
  PanelLeftOpen,
  ScanFace,
  ScrollText,
  Server,
  Settings2,
  ShieldCheck,
  Video,
} from 'lucide-vue-next'
import { useUiStore } from '@/stores/ui'
import { api } from '@/api'
import BrandMark from '@/components/BrandMark.vue'
import { cn } from '@/utils/cn'

const ui = useUiStore()
const route = useRoute()

// 推理后端真实状态（后端按 DASHSCOPE_API_KEY 是否配置判定），失败时保持未接入文案
const inferenceConnected = ref(false)
onMounted(async () => {
  try {
    inferenceConnected.value = (await api.getSystemInfo()).inferenceConnected
  } catch {
    /* 离线时保持未接入文案 */
  }
})

const groups = [
  {
    label: '工作台',
    items: [{ label: '系统总览', to: '/overview', icon: LayoutDashboard }],
  },
  {
    label: '实时监测',
    items: [
      { label: '实时监控', to: '/monitor', icon: MonitorPlay },
      { label: '护理行为识别', to: '/recognition', icon: ScanFace },
      { label: '音频事件', to: '/audio', icon: AudioLines },
    ],
  },
  {
    label: '设备与模型',
    items: [
      { label: '视频设备', to: '/devices/video', icon: Video },
      { label: '边缘设备', to: '/devices/edge', icon: Server },
      { label: '模型管理', to: '/models', icon: Blocks },
    ],
  },
  {
    label: '数据管理',
    items: [
      { label: '识别记录', to: '/records', icon: ScrollText },
      { label: '数据缓存与续传', to: '/cache', icon: CloudUpload },
    ],
  },
  {
    label: '系统管理',
    items: [{ label: '系统设置', to: '/settings', icon: Settings2 }],
  },
]

const collapsed = computed(() => ui.sidebarCollapsed)

function isActive(to: string) {
  return route.path === to
}
</script>

<template>
  <!-- 移动端遮罩 -->
  <Transition name="fade">
    <div
      v-if="ui.mobileNavOpen"
      class="fixed inset-0 z-40 bg-brand-900/45 backdrop-blur-[2px] lg:hidden"
      @click="ui.mobileNavOpen = false"
    />
  </Transition>

  <aside
    :class="
      cn(
        'fixed inset-y-0 left-0 z-50 flex flex-col overflow-hidden bg-brand-900 transition-[width,transform] duration-[280ms] ease-out',
        collapsed ? 'w-[76px]' : 'w-[250px]',
        'max-lg:w-[252px]',
        ui.mobileNavOpen ? 'max-lg:translate-x-0' : 'max-lg:-translate-x-full',
      )
    "
  >
    <!-- 顶部光晕与细网格 -->
    <div
      class="pointer-events-none absolute inset-x-0 top-0 h-64 opacity-70"
      style="background: radial-gradient(120% 80% at 18% -10%, rgba(62, 142, 128, 0.28) 0%, transparent 62%)"
    />
    <div class="pointer-events-none absolute inset-0 opacity-[0.05] sidebar-grid" />

    <!-- 品牌 -->
    <div class="relative flex h-[62px] shrink-0 items-center gap-2.5 px-4">
      <BrandMark :size="32" />
      <Transition name="fade">
        <div v-if="!collapsed" class="min-w-0 flex-1">
          <p class="font-serif text-[11.5px] font-semibold leading-[1.4] tracking-[0.02em] text-white">基于多模态边缘计算的照护行为实时识别软件</p>
          <p class="mt-0.5 truncate text-[8px] font-medium uppercase tracking-[0.12em] text-shell-dim/70">
            Real-time Care Behavior Recognition
          </p>
        </div>
      </Transition>
      <button
        class="ml-auto hidden shrink-0 rounded-xs p-1.5 text-shell-dim/60 transition-colors hover:bg-white/10 hover:text-white lg:block"
        :aria-label="collapsed ? '展开导航' : '折叠导航'"
        @click="ui.toggleSidebar()"
      >
        <PanelLeftOpen v-if="collapsed" class="h-4 w-4" />
        <PanelLeftClose v-else class="h-4 w-4" />
      </button>
    </div>

    <!-- 导航 -->
    <nav class="relative flex-1 overflow-y-auto overflow-x-hidden px-2.5 pb-4 pt-2">
      <div v-for="(group, gi) in groups" :key="group.label" :class="gi > 0 && 'mt-5'">
        <p
          v-if="!collapsed"
          class="mb-1.5 px-2 text-[10px] font-medium uppercase tracking-[0.12em] text-shell-dim/45"
        >
          {{ group.label }}
        </p>
        <div v-else class="mx-auto mb-2 h-px w-6 bg-white/10" :class="gi === 0 && 'hidden'" />

        <RouterLink
          v-for="item in group.items"
          :key="item.to"
          :to="item.to"
          :title="collapsed ? item.label : undefined"
          :class="
            cn(
              'group relative mb-0.5 flex h-9 items-center gap-2.5 rounded-sm px-2.5 transition-colors duration-150',
              isActive(item.to)
                ? 'bg-white/[0.075] text-white'
                : 'text-shell-dim/85 hover:bg-white/[0.045] hover:text-white/95',
            )
          "
          @click="ui.mobileNavOpen = false"
        >
          <span
            v-if="isActive(item.to)"
            class="absolute -left-2.5 top-1/2 h-4 w-[2px] -translate-y-1/2 rounded-r-pill bg-teal-500"
          />
          <component
            :is="item.icon"
            class="h-[17px] w-[17px] shrink-0 transition-colors"
            :class="isActive(item.to) ? 'text-teal-100' : 'text-shell-dim/60 group-hover:text-shell-dim'"
            :stroke-width="1.8"
          />
          <span v-if="!collapsed" class="truncate text-[13px] font-medium">{{ item.label }}</span>
        </RouterLink>
      </div>
    </nav>

    <!-- 底部状态 -->
    <div class="relative shrink-0 border-t border-white/[0.07] px-2.5 py-3">
      <div
        v-if="!collapsed"
        class="rounded-sm border border-white/[0.08] bg-white/[0.035] px-2.5 py-2.5"
      >
        <div class="flex items-center justify-between">
          <span class="flex items-center gap-1.5 text-[11px] font-medium text-white/85">
            <ShieldCheck class="h-3.5 w-3.5 text-teal-500" />
            边缘节点 · 东区
          </span>
          <span class="h-1.5 w-1.5 animate-pulse-dot rounded-full bg-teal-500" />
        </div>
        <p class="mt-1.5 text-[10px] leading-4 text-shell-dim/65">
          {{ inferenceConnected ? '推理服务已接入 · 阿里云百炼云端模型' : '云端推理待配置 · 千问模型未接入' }}
        </p>
      </div>
      <div v-else class="flex justify-center">
        <span class="h-1.5 w-1.5 animate-pulse-dot rounded-full bg-teal-500" />
      </div>
      <p v-if="!collapsed" class="mt-2.5 px-1 text-[10px] tracking-wide text-shell-dim/35">
        V1.0.0 · 内测构建
      </p>
    </div>
  </aside>
</template>

<style scoped>
.sidebar-grid {
  background-image: linear-gradient(rgba(255, 255, 255, 0.5) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.5) 1px, transparent 1px);
  background-size: 28px 28px;
}
</style>
