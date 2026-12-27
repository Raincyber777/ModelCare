<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { onClickOutside } from '@vueuse/core'
import {
  Bell,
  CheckCheck,
  ChevronRight,
  LifeBuoy,
  LogOut,
  Menu,
  Moon,
  Settings2,
  Sun,
  UserRound,
} from 'lucide-vue-next'
import { useSessionStore } from '@/stores/session'
import { useUiStore } from '@/stores/ui'
import { api } from '@/api'
import StatusIndicator from '@/components/StatusIndicator.vue'
import AppModal from '@/components/ui/AppModal.vue'

const accountOpen = ref(false)
const helpOpen = ref(false)

// 推理服务状态：后端按 DASHSCOPE_API_KEY 是否配置返回（行为/音频识别均走云端模型）
const inferenceConnected = ref(false)
onMounted(async () => {
  try {
    inferenceConnected.value = (await api.getSystemInfo()).inferenceConnected
  } catch {
    /* 拉取失败保持「待接入」显示 */
  }
})

const route = useRoute()
const router = useRouter()
const ui = useUiStore()
const session = useSessionStore()

const group = computed(() => (route.meta.group as string) ?? '工作台')
const title = computed(() => (route.meta.title as string) ?? '')

const notificationOpen = ref(false)
const userOpen = ref(false)
const notifRef = ref<HTMLElement | null>(null)
const userRef = ref<HTMLElement | null>(null)

onClickOutside(notifRef, () => (notificationOpen.value = false))
onClickOutside(userRef, () => (userOpen.value = false))

const notifications = [
  {
    id: 1,
    tone: 'warn' as const,
    title: '视频源「浴室前室」离线',
    time: '3 小时前',
    description: '未响应 RTSP DESCRIBE 请求，建议检查设备供电与网络。',
  },
  {
    id: 2,
    tone: 'danger' as const,
    title: '2 条同步批次失败',
    time: '38 分钟前',
    description: '上行链路超时，已进入自动重试队列。',
  },
  {
    id: 3,
    tone: 'info' as const,
    title: '5 条识别结果待复核',
    time: '12 分钟前',
    description: '置信度处于复核阈值区间，等待护理主管确认。',
  },
]

function goSettings() {
  userOpen.value = false
  router.push('/settings')
}

async function signOut() {
  await session.logout()
  userOpen.value = false
  router.push('/login')
}
</script>

<template>
  <header
    class="sticky top-0 z-30 flex h-[62px] shrink-0 items-center gap-3 border-b border-line/80 bg-canvas/85 px-4 backdrop-blur-md lg:px-7"
  >
    <button
      class="rounded-sm p-1.5 text-ink-600 transition-colors hover:bg-inset hover:text-ink-900 lg:hidden"
      aria-label="打开导航"
      @click="ui.toggleMobileNav()"
    >
      <Menu class="h-4.5 w-4.5" />
    </button>

    <!-- 面包屑 -->
    <div class="flex min-w-0 items-center gap-1.5 text-sm">
      <span class="hidden text-ink-400 sm:inline">照护行为实时识别软件</span>
      <ChevronRight class="hidden h-3 w-3 shrink-0 text-ink-300 sm:inline" />
      <span class="hidden text-ink-500 sm:inline">{{ group }}</span>
      <ChevronRight class="hidden h-3 w-3 shrink-0 text-ink-300 sm:inline" />
      <span class="truncate font-medium text-ink-900">{{ title }}</span>
    </div>

    <div class="ml-auto flex items-center gap-1.5">
      <!-- 系统运行状态 -->
      <div class="hidden items-center gap-2 rounded-pill border border-line bg-surface px-2.5 py-1 md:flex">
        <StatusIndicator tone="ok" label="系统运行正常" pulse size="sm" />
        <span class="h-3 w-px bg-line" />
        <StatusIndicator
          :tone="inferenceConnected ? 'ok' : 'warn'"
          :label="inferenceConnected ? '推理服务 · 云端模型已接入' : '推理服务 · 待接入'"
          :pulse="inferenceConnected"
          size="sm"
        />
      </div>

      <div class="mx-1 hidden h-4 w-px bg-line md:block" />

      <!-- 通知 -->
      <div ref="notifRef" class="relative">
        <button
          class="relative flex h-8 w-8 items-center justify-center rounded-sm text-ink-500 transition-colors hover:bg-inset hover:text-ink-900"
          aria-label="通知"
          @click="notificationOpen = !notificationOpen"
        >
          <Bell class="h-4 w-4" />
          <span class="absolute right-1.5 top-1.5 h-1.5 w-1.5 rounded-full bg-warn-500 ring-2 ring-canvas" />
        </button>
        <Transition name="slide-fade">
          <div
            v-if="notificationOpen"
            class="absolute right-0 top-[calc(100%+8px)] w-[320px] overflow-hidden rounded-md border border-line bg-surface shadow-lg"
          >
            <div class="flex items-center justify-between border-b border-line/80 px-3.5 py-2.5">
              <p class="text-sm font-medium text-ink-900">通知与告警</p>
            </div>
            <ul class="max-h-[320px] overflow-y-auto">
              <li
                v-for="item in notifications"
                :key="item.id"
                class="flex gap-2.5 border-b border-line/60 px-3.5 py-3 transition-colors last:border-0 hover:bg-surface-muted/60"
              >
                <StatusIndicator :tone="item.tone" :label="''" class="mt-1.5" />
                <div class="min-w-0">
                  <p class="text-sm font-medium text-ink-800">{{ item.title }}</p>
                  <p class="mt-0.5 text-xs leading-5 text-ink-500">{{ item.description }}</p>
                  <p class="mt-1 text-[11px] text-ink-300">{{ item.time }}</p>
                </div>
              </li>
            </ul>
            <div class="flex items-center justify-between bg-surface-muted/50 px-3.5 py-2">
              <span class="flex items-center gap-1 text-[11px] text-ink-400">
                <CheckCheck class="h-3 w-3" /> 告警阈值可在系统设置中调整
              </span>
              <RouterLink to="/settings" class="text-[11px] text-brand-600 hover:underline" @click="notificationOpen = false">
                设置
              </RouterLink>
            </div>
          </div>
        </Transition>
      </div>

      <!-- 主题 -->
      <button
        class="flex h-8 w-8 items-center justify-center rounded-sm text-ink-500 transition-colors hover:bg-inset hover:text-ink-900"
        :aria-label="ui.theme === 'light' ? '切换深色主题' : '切换浅色主题'"
        @click="ui.toggleTheme()"
      >
        <Moon v-if="ui.theme === 'light'" class="h-4 w-4" />
        <Sun v-else class="h-4 w-4" />
      </button>

      <!-- 用户 -->
      <div ref="userRef" class="relative ml-0.5">
        <button
          class="flex items-center gap-2 rounded-sm py-1 pl-1 pr-2 transition-colors hover:bg-inset"
          @click="userOpen = !userOpen"
        >
          <span class="flex h-7 w-7 items-center justify-center rounded-full bg-brand-100 text-[11px] font-semibold text-brand-700">
            演
          </span>
          <span class="hidden text-left leading-tight sm:block">
            <span class="block text-xs font-medium text-ink-900">{{ session.displayName }}</span>
            <span class="block text-[10px] text-ink-400">{{ session.user?.role }}</span>
          </span>
        </button>
        <Transition name="slide-fade">
          <div
            v-if="userOpen"
            class="absolute right-0 top-[calc(100%+8px)] w-[220px] overflow-hidden rounded-md border border-line bg-surface shadow-lg"
          >
            <div class="border-b border-line/80 px-3.5 py-3">
              <p class="text-sm font-medium text-ink-900">{{ session.displayName }}</p>
              <p class="mt-0.5 text-xs text-ink-500">账号：{{ session.user?.account }}</p>
            </div>
            <div class="p-1">
              <button
                class="flex w-full items-center gap-2 rounded-xs px-2.5 py-2 text-left text-sm text-ink-700 transition-colors hover:bg-surface-muted"
                @click="goSettings"
              >
                <Settings2 class="h-3.5 w-3.5 text-ink-400" /> 系统设置
              </button>
              <button
                class="flex w-full items-center gap-2 rounded-xs px-2.5 py-2 text-left text-sm text-ink-700 transition-colors hover:bg-surface-muted"
                @click="userOpen = false; accountOpen = true"
              >
                <UserRound class="h-3.5 w-3.5 text-ink-400" /> 账号信息
              </button>
              <button
                class="flex w-full items-center gap-2 rounded-xs px-2.5 py-2 text-left text-sm text-ink-700 transition-colors hover:bg-surface-muted"
                @click="userOpen = false; helpOpen = true"
              >
                <LifeBuoy class="h-3.5 w-3.5 text-ink-400" /> 使用帮助
              </button>
            </div>
            <div class="border-t border-line/80 p-1">
              <button
                class="flex w-full items-center gap-2 rounded-xs px-2.5 py-2 text-left text-sm text-danger-600 transition-colors hover:bg-danger-100/60"
                @click="signOut"
              >
                <LogOut class="h-3.5 w-3.5" /> 退出登录
              </button>
            </div>
          </div>
        </Transition>
      </div>
    </div>

    <!-- 账号信息弹窗 -->
    <AppModal :open="accountOpen" title="账号信息" @close="accountOpen = false">
      <dl class="flex flex-col gap-3 text-sm">
        <div class="flex justify-between">
          <dt class="text-ink-500">姓名</dt>
          <dd class="font-medium text-ink-800">{{ session.user?.name ?? '—' }}</dd>
        </div>
        <div class="flex justify-between">
          <dt class="text-ink-500">账号</dt>
          <dd class="font-mono text-ink-800">{{ session.user?.account ?? '—' }}</dd>
        </div>
        <div class="flex justify-between">
          <dt class="text-ink-500">角色</dt>
          <dd class="text-ink-800">{{ session.user?.role ?? '—' }}</dd>
        </div>
      </dl>
    </AppModal>

    <!-- 使用帮助弹窗 -->
    <AppModal :open="helpOpen" title="使用帮助" @close="helpOpen = false">
      <div class="flex flex-col gap-3 text-sm text-ink-700">
        <p><strong class="text-ink-900">快速开始</strong></p>
        <p>1. 登录后从系统总览查看全院状态</p>
        <p>2. 实时监控页查看通道画面，点击通道清单切换</p>
        <p>3. 护理行为识别页对「待复核」事件进行确认/误报标注</p>
        <p>4. 音频事件页可开启麦克风，系统通过千问模型实时识别声音</p>
        <p>5. 数据缓存页处理同步失败批次</p>
        <p class="pt-2 text-ink-500">如需更多帮助，请联系机构管理员。</p>
      </div>
    </AppModal>
  </header>
</template>
