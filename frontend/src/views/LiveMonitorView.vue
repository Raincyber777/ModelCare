<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import {
  AudioLines,
  Clock,
  Eye,
  EyeOff,
  Maximize2,
  Minimize2,
  MonitorPlay,
  Pause,
  Play,
  RefreshCw,
  Square,
} from 'lucide-vue-next'
import { api, USE_MOCK } from '@/api'
import type { AudioEvent, RecognitionEvent, VideoSource } from '@/types'
import { subscribeLiveFeed } from '@/mock/realtime'
import PageHeader from '@/components/PageHeader.vue'
import PanelCard from '@/components/PanelCard.vue'
import VideoMonitorCard from '@/components/VideoMonitorCard.vue'
import RecognitionEventItem from '@/components/RecognitionEventItem.vue'
import RecognitionDetailDrawer from '@/components/RecognitionDetailDrawer.vue'
import StatusIndicator from '@/components/StatusIndicator.vue'
import AppButton from '@/components/ui/AppButton.vue'
import AppSelect from '@/components/ui/AppSelect.vue'
import AppTag from '@/components/ui/AppTag.vue'
import SegmentedControl from '@/components/ui/SegmentedControl.vue'
import LoadingState from '@/components/LoadingState.vue'
import { deviceStatusMeta, statusTextClass } from '@/utils/status'
import { formatRelative, formatTime, maskRtsp } from '@/utils/format'

const router = useRouter()

const loading = ref(true)
const sources = ref<VideoSource[]>([])
const selectedId = ref<string | null>(null)
const layout = ref<'2x2' | 'focus' | 'single'>('2x2')
const area = ref('all')
const liveEvents = ref<RecognitionEvent[]>([])
const audioPool = ref<AudioEvent[]>([])
const paused = ref(false)
const drawerOpen = ref(false)
const activeEvent = ref<RecognitionEvent | null>(null)
const showRtsp = ref(false)
const clock = ref('')

let stopFeed: (() => void) | null = null
let clockTimer: number | undefined

function tickClock() {
  const d = new Date()
  const pad = (n: number) => String(n).padStart(2, '0')
  clock.value = `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

function startFeed() {
  if (stopFeed) return
  // 真实接口模式下不再注入模拟事件，右侧面板只展示真实模型产出
  if (!USE_MOCK) return
  stopFeed = subscribeLiveFeed((tick) => {
    liveEvents.value = [tick.recognition, ...liveEvents.value].slice(0, 12)
    if (tick.audio) audioPool.value = [tick.audio, ...audioPool.value].slice(0, 30)
  })
}

function stopLiveFeed() {
  stopFeed?.()
  stopFeed = null
}

/* —— 演示模式：本地视频作为监控画面，模型识别产出真实事件 —— */
const demoFiles = ref<Record<string, { file: File; url: string }>>({})

const hasDemo = computed(() => Object.keys(demoFiles.value).length > 0)

// 有演示视频在播时停掉 mock 流，让右侧事件面板只展示真实模型产出
watch(hasDemo, (active) => {
  if (active) stopLiveFeed()
  else if (!paused.value) startFeed()
})

function setDemoFile(sourceId: string, file: File) {
  const prev = demoFiles.value[sourceId]
  if (prev) URL.revokeObjectURL(prev.url)
  demoFiles.value[sourceId] = { file, url: URL.createObjectURL(file) }
}

function stopDemo(sourceId: string) {
  const prev = demoFiles.value[sourceId]
  if (prev) URL.revokeObjectURL(prev.url)
  const next = { ...demoFiles.value }
  delete next[sourceId]
  demoFiles.value = next
}

/** 演示中的通道在本页按在线呈现（仅展示层覆盖，不写库） */
function demoSource(source: VideoSource): VideoSource {
  return demoFiles.value[source.id] ? { ...source, status: 'online', note: '演示视频回放分析中' } : source
}

function demoPlaybackOf(sourceId: string): { url: string; fileName: string } | null {
  const entry = demoFiles.value[sourceId]
  return entry ? { url: entry.url, fileName: entry.file.name } : null
}

function onFrameAnalyzed(result: { detected: boolean; extended?: boolean; event?: RecognitionEvent }) {
  if (!result.detected || !result.event) return
  const event = result.event
  // 合并窗口内被延长的事件已存在于列表，原地更新避免 key 重复
  const exists = liveEvents.value.some((e) => e.id === event.id)
  liveEvents.value = exists
    ? liveEvents.value.map((e) => (e.id === event.id ? event : e))
    : [event, ...liveEvents.value].slice(0, 12)
}

function onAudioAnalyzed(result: {
  detected: boolean
  type?: string
  confidence?: number
  eventId?: string
  linkedRecognitionId?: string | null
}) {
  if (!result.detected || !result.eventId) return
  const event: AudioEvent = {
    id: result.eventId,
    type: (result.type ?? 'call') as AudioEvent['type'],
    confidence: result.confidence ?? 0,
    occurredAt: new Date().toISOString(),
    inputId: null,
    linkedRecognitionId: result.linkedRecognitionId ?? null,
    status: 'review',
    origin: 'live',
  }
  audioPool.value = [event, ...audioPool.value].slice(0, 30)
}

onBeforeUnmount(() => {
  Object.values(demoFiles.value).forEach((d) => URL.revokeObjectURL(d.url))
})

function togglePause() {
  paused.value = !paused.value
  if (paused.value) stopLiveFeed()
  else startFeed()
}

async function load() {
  loading.value = true
  sources.value = await api.listSources()
  const seeded = await api.listEvents({ pageSize: 3 })
  liveEvents.value = seeded.items
  selectedId.value = sources.value.find((s) => s.status === 'online')?.id ?? sources.value[0]?.id ?? null
  loading.value = false
  startFeed()
}

onMounted(() => {
  tickClock()
  clockTimer = window.setInterval(tickClock, 1000)
  load()
})

onBeforeUnmount(() => {
  stopLiveFeed()
  window.clearInterval(clockTimer)
})

const areas = computed(() => {
  const set = new Set(sources.value.map((s) => s.area.split(' · ')[0]))
  return [{ label: '全部区域', value: 'all' }, ...Array.from(set).map((a) => ({ label: a, value: a }))]
})

const filtered = computed(() =>
  area.value === 'all' ? sources.value : sources.value.filter((s) => s.area.startsWith(area.value)),
)

const visible = computed(() => {
  const list = [...filtered.value]
  return list.sort((a, b) => {
    const rank = (s: VideoSource) => (s.status === 'online' ? 0 : s.status === 'degraded' ? 1 : s.status === 'connecting' ? 2 : 3)
    return rank(a) - rank(b)
  })
})

const gridSources = computed(() => {
  if (!selectedId.value) return visible.value.slice(0, 4)
  // 把选中通道放第一个，其余按排序取
  const selected = visible.value.find((s) => s.id === selectedId.value)
  const rest = visible.value.filter((s) => s.id !== selectedId.value)
  const list = selected ? [selected, ...rest] : rest
  return list.slice(0, 4)
})
const selected = computed(() => sources.value.find((s) => s.id === selectedId.value) ?? null)

const onlineCount = computed(
  () => sources.value.filter((s) => s.status === 'online' || s.status === 'degraded').length,
)

const layoutOptions = [
  { label: '四宫格', value: '2x2' },
  { label: '主画面', value: 'focus' },
  { label: '单路', value: 'single' },
]

function select(source: VideoSource) {
  selectedId.value = source.id
}

function channelOf(id: string) {
  const digits = id.replace(/\D/g, '')
  return `CH-${(digits || '00').padStart(2, '0')}`
}

function expand(source: VideoSource) {
  selectedId.value = source.id
  layout.value = 'single'
}

function goFullscreen() {
  // 如果已经在主画面模式，切回四宫格；否则切到主画面
  if (layout.value === 'focus') {
    layout.value = '2x2'
  } else {
    layout.value = 'focus'
  }
}

function openEvent(event: RecognitionEvent) {
  activeEvent.value = event
  drawerOpen.value = true
}

function onReviewed(updated: RecognitionEvent) {
  liveEvents.value = liveEvents.value.map((e) => (e.id === updated.id ? updated : e))
}
</script>

<template>
  <div class="mx-auto max-w-[1600px]">
    <PageHeader
      eyebrow="Real-time Monitoring"
      title="实时监控"
      description="多路视频统一监测与实时识别事件观察。可将本地视频上传到任一通道作为演示画面，由千问视觉模型实时识别护理行为并产生真实事件。"
    >
      <template #actions>
        <div class="hidden items-center gap-2 rounded-sm border border-line bg-surface px-2.5 py-1.5 sm:flex">
          <span class="h-1.5 w-1.5 animate-pulse-dot rounded-full bg-teal-500" />
          <span class="text-[11px] text-ink-500">实时链路</span>
          <span class="tnum font-mono text-[11px] text-ink-800">{{ clock }}</span>
        </div>
        <AppButton size="sm" @click="load">
          <template #icon><RefreshCw class="h-3.5 w-3.5" /></template>
          重新连接
        </AppButton>
      </template>
    </PageHeader>

    <LoadingState v-if="loading" class="mt-8" :rows="5" label="正在载入视频源与识别事件" />

    <div v-else class="mt-4 grid grid-cols-1 gap-4 xl:grid-cols-[minmax(0,1fr)_328px]">
      <!-- 监控工作区 -->
      <section class="flex flex-col overflow-hidden rounded-xl bg-shell-900 p-3 shadow-[0_26px_60px_-46px_rgba(8,26,42,0.85)]">
        <header class="flex flex-wrap items-center justify-between gap-3 px-1.5 pb-3 pt-1">
          <div class="flex items-center gap-3">
            <span class="flex items-center gap-1.5 text-xs font-medium text-white/90">
              <MonitorPlay class="h-4 w-4 text-teal-500" />
              实时画面
            </span>
            <span class="tnum rounded-xs border border-white/10 bg-white/[0.05] px-1.5 py-0.5 text-[10px] text-shell-dim">
              {{ onlineCount }} / {{ sources.length }} 路在线
            </span>
            <div class="w-[128px]">
              <AppSelect v-model="area" :options="areas" size="sm" tone="dark" aria-label="护理区域" />
            </div>
          </div>
          <div class="flex items-center gap-2">
            <SegmentedControl v-model="layout" :options="layoutOptions" size="sm" tone="dark" />
            <button
              class="flex h-7 w-7 items-center justify-center rounded-xs border border-white/12 text-white/60 transition-colors hover:border-white/25 hover:text-white"
              :title="layout === 'focus' ? '退出主画面' : '主画面查看'"
              @click="goFullscreen"
            >
              <Minimize2 v-if="layout === 'focus'" class="h-3.5 w-3.5" />
              <Maximize2 v-else class="h-3.5 w-3.5" />
            </button>
          </div>
        </header>

        <!-- 四宫格 -->
        <div v-if="layout === '2x2'" class="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
          <VideoMonitorCard
            v-for="source in gridSources"
            :key="source.id"
            :source="demoSource(source)"
            :selected="source.id === selectedId"
            :demo="demoPlaybackOf(source.id)"
            @select="select"
            @expand="expand"
            @demo-file="(f: File) => setDemoFile(source.id, f)"
            @demo-stop="stopDemo(source.id)"
            @frame-analyzed="onFrameAnalyzed"
            @audio-analyzed="onAudioAnalyzed"
          />
          <div
            v-if="gridSources.length < 4"
            class="flex aspect-video items-center justify-center rounded-md border border-dashed border-white/10 bg-white/[0.02]"
          >
            <div class="text-center">
              <Square class="mx-auto h-4 w-4 text-white/25" />
              <p class="mt-2 text-[11px] text-shell-dim/60">该区域可用视频源不足 4 路</p>
              <RouterLink to="/devices/video" class="mt-1 inline-block text-[11px] text-teal-100/80 hover:underline">
                新增视频源
              </RouterLink>
            </div>
          </div>
        </div>

        <!-- 主画面 + 缩略图 -->
        <div v-else-if="layout === 'focus'" class="flex flex-col gap-2.5">
          <div class="mx-auto w-full max-w-[1080px]">
            <VideoMonitorCard
              v-if="selected"
              :source="demoSource(selected)"
              :selected="true"
              :demo="demoPlaybackOf(selected.id)"
              @select="select"
              @expand="expand"
              @demo-file="(f: File) => setDemoFile(selected?.id ?? '', f)"
              @demo-stop="selected && stopDemo(selected.id)"
              @frame-analyzed="onFrameAnalyzed"
              @audio-analyzed="onAudioAnalyzed"
            />
          </div>
          <div class="flex gap-2 overflow-x-auto pb-1">
            <button
              v-for="source in filtered"
              :key="source.id"
              class="flex shrink-0 items-center gap-2 rounded-xs border px-2.5 py-1.5 text-[11px] transition-colors"
              :class="
                source.id === selectedId
                  ? 'border-teal-500/45 bg-teal-500/10 text-teal-100'
                  : 'border-white/10 bg-white/[0.03] text-shell-dim hover:border-white/25 hover:text-white/90'
              "
              @click="select(source)"
            >
              <span
                class="h-1.5 w-1.5 rounded-full"
                :class="
                  source.status === 'online'
                    ? 'bg-ok-500'
                    : source.status === 'degraded'
                      ? 'bg-warn-500'
                      : source.status === 'connecting'
                        ? 'bg-brand-500'
                        : 'bg-danger-500'
                "
              />
              {{ source.name }}
            </button>
          </div>
        </div>

        <!-- 单路 -->
        <div v-else class="flex flex-col gap-2.5">
          <div class="mx-auto w-full max-w-[1080px]">
            <VideoMonitorCard
              v-if="selected"
              :source="demoSource(selected)"
              :selected="true"
              :demo="demoPlaybackOf(selected.id)"
              @select="select"
              @expand="expand"
              @demo-file="(f: File) => setDemoFile(selected?.id ?? '', f)"
              @demo-stop="selected && stopDemo(selected.id)"
              @frame-analyzed="onFrameAnalyzed"
              @audio-analyzed="onAudioAnalyzed"
            />
          </div>
          <div class="flex gap-2 overflow-x-auto pb-1">
            <button
              v-for="source in filtered"
              :key="source.id"
              class="flex shrink-0 items-center gap-2 rounded-xs border px-2.5 py-1.5 text-[11px] transition-colors"
              :class="
                source.id === selectedId
                  ? 'border-teal-500/45 bg-teal-500/10 text-teal-100'
                  : 'border-white/10 bg-white/[0.03] text-shell-dim hover:border-white/25 hover:text-white/90'
              "
              @click="select(source)"
            >
              <span
                class="h-1.5 w-1.5 rounded-full"
                :class="
                  source.status === 'online'
                    ? 'bg-ok-500'
                    : source.status === 'degraded'
                      ? 'bg-warn-500'
                      : source.status === 'connecting'
                        ? 'bg-brand-500'
                        : 'bg-danger-500'
                "
              />
              {{ source.name }}
            </button>
          </div>
        </div>

        <!-- 通道清单：填满工作区剩余高度 -->
        <div class="mt-3 flex min-h-[132px] flex-1 flex-col overflow-hidden rounded-md border border-white/[0.07] bg-white/[0.02]">
          <div class="flex shrink-0 items-center justify-between border-b border-white/[0.06] px-3 py-1.5">
            <span class="flex items-center gap-1.5 text-[10px] font-medium text-white/70">
              <MonitorPlay class="h-3 w-3 text-teal-500/80" />
              通道清单
            </span>
            <span class="text-[10px] text-shell-dim/50">{{ visible.length }} 路 · 点击切换当前画面</span>
          </div>
          <ul class="grid min-h-0 flex-1 grid-cols-1 gap-x-3 overflow-y-auto px-1.5 py-1 md:grid-cols-2">
            <li v-for="source in visible" :key="source.id">
              <button
                type="button"
                class="flex w-full items-center gap-2 rounded-xs px-2 py-1.5 text-left transition-colors"
                :class="source.id === selectedId ? 'bg-white/[0.07]' : 'hover:bg-white/[0.04]'"
                @click="select(source)"
              >
                <span
                  class="h-1.5 w-1.5 shrink-0 rounded-full"
                  :class="
                    source.status === 'online'
                      ? 'bg-ok-500'
                      : source.status === 'degraded'
                        ? 'bg-warn-500'
                        : source.status === 'connecting'
                          ? 'bg-brand-500'
                          : 'bg-danger-500'
                  "
                />
                <span class="shrink-0 font-mono text-[10px] text-shell-dim/75">{{ channelOf(source.id) }}</span>
                <span
                  class="min-w-0 flex-1 truncate text-[11px]"
                  :class="source.id === selectedId ? 'font-medium text-white' : 'text-shell-ink/90'"
                >
                  {{ source.name }}
                </span>
                <span class="hidden shrink-0 text-[10px] lg:inline" :class="statusTextClass[source.status]">
                  {{ deviceStatusMeta[source.status].label }}
                </span>
                <span class="shrink-0 font-mono text-[10px] text-shell-dim/70">{{ source.fps }}F</span>
              </button>
            </li>
          </ul>
        </div>
      </section>

      <!-- 右侧事件栏 -->
      <aside class="flex flex-col gap-4">
        <PanelCard
          title="实时识别事件"
          :padded="false"
          class="min-h-[380px]"
        >
          <template #badge>
            <span
              class="inline-flex items-center gap-1.5 rounded-pill border px-2.5 py-0.5 text-[10px] font-medium"
              :class="paused ? 'border-idle-500/30 bg-idle-100 text-ink-500' : 'border-teal-500/35 bg-teal-100/70 text-teal-600'"
            >
              <span class="h-1.5 w-1.5 rounded-full" :class="paused ? 'bg-idle-500' : 'animate-pulse-dot bg-teal-500'" />
              {{ paused ? '已暂停' : 'LIVE' }}
            </span>
          </template>
          <template #actions>
            <button
              class="flex h-7 w-7 items-center justify-center rounded-xs border border-line text-ink-500 transition-colors hover:border-line-strong hover:text-ink-900"
              :title="paused ? '继续推送' : '暂停推送'"
              @click="togglePause"
            >
              <Play v-if="paused" class="h-3 w-3" />
              <Pause v-else class="h-3 w-3" />
            </button>
          </template>

          <div class="max-h-[420px] overflow-y-auto px-2 pb-2">
            <TransitionGroup name="list">
              <RecognitionEventItem
                v-for="event in liveEvents"
                :key="event.id"
                :event="event"
                compact
                :live="event.status === 'processing'"
                :show-status="false"
                @select="openEvent"
              />
            </TransitionGroup>
            <p v-if="!liveEvents.length" class="py-6 text-center text-xs text-ink-400">
              暂无实时事件，等待推送
            </p>
          </div>
        </PanelCard>

        <!-- 当前画面信息 -->
        <PanelCard v-if="selected" title="画面信息">
          <template #actions>
            <StatusIndicator
              :tone="deviceStatusMeta[selected.status].tone"
              :label="deviceStatusMeta[selected.status].label"
              variant="pill"
            />
          </template>
          <dl class="divide-y divide-line/70">
            <div class="flex items-center justify-between py-2 text-xs">
              <dt class="text-ink-500">护理区域</dt>
              <dd class="text-ink-800">{{ selected.area }}</dd>
            </div>
            <div class="flex items-center justify-between py-2 text-xs">
              <dt class="text-ink-500">分辨率 / 帧率</dt>
              <dd class="tnum font-mono text-[11px] text-ink-700">
                {{ selected.resolution }} · {{ selected.fps }} FPS
              </dd>
            </div>
            <div class="flex items-center justify-between py-2 text-xs">
              <dt class="text-ink-500">解码延迟</dt>
              <dd class="tnum text-ink-800">{{ selected.latencyMs ?? '—' }} ms</dd>
            </div>
            <div class="flex items-center justify-between py-2 text-xs">
              <dt class="text-ink-500">最近连接</dt>
              <dd class="text-ink-800">{{ formatRelative(selected.lastConnectedAt) }}</dd>
            </div>
            <div class="py-2">
              <div class="flex items-center justify-between text-xs">
                <dt class="text-ink-500">RTSP 地址</dt>
                <button
                  class="flex items-center gap-1 text-[11px] text-brand-600 hover:underline"
                  @click="showRtsp = !showRtsp"
                >
                  <EyeOff v-if="showRtsp" class="h-3 w-3" />
                  <Eye v-else class="h-3 w-3" />
                  {{ showRtsp ? '隐藏' : '显示' }}
                </button>
              </div>
              <dd class="mt-1 break-all rounded-xs bg-surface-muted/70 px-2 py-1.5 font-mono text-[10px] leading-4 text-ink-500">
                {{ showRtsp ? selected.rtsp : maskRtsp(selected.rtsp) }}
              </dd>
            </div>
          </dl>
          <div class="mt-2 flex items-center gap-2 border-t border-line/70 pt-3">
            <AppTag :tone="selected.recognitionEnabled ? 'teal' : 'neutral'">
              {{ selected.recognitionEnabled ? '识别已启用' : '识别未启用' }}
            </AppTag>
            <AppButton size="sm" variant="ghost" class="ml-auto" @click="router.push('/devices/video')">
              设备配置
            </AppButton>
          </div>
        </PanelCard>

        <!-- 音频通道 -->
        <div class="rounded-lg border border-line bg-surface p-4 shadow-sm">
          <div class="flex items-start justify-between">
            <div class="flex items-center gap-2">
              <span class="flex h-7 w-7 items-center justify-center rounded-xs bg-inset text-ink-400">
                <AudioLines class="h-3.5 w-3.5" />
              </span>
              <div>
                <p class="text-xs font-medium text-ink-800">环境音频通道</p>
                <p class="text-[10px] text-ink-400">未配置独立采集设备 · 识别经由千问云端模型</p>
              </div>
            </div>
            <StatusIndicator tone="ok" label="云端识别 · 已接入" variant="pill" />
          </div>
          <p class="mt-2.5 flex items-center gap-1.5 text-[11px] leading-5 text-ink-500">
            <Clock class="h-3 w-3 text-ink-300" />
            最近音频事件
            <span class="tnum">{{ audioPool[0] ? formatTime(audioPool[0].occurredAt, true) : '—' }}</span>
          </p>
          <RouterLink to="/audio" class="mt-2 inline-flex items-center gap-1 text-[11px] text-brand-600 hover:underline">
            查看音频事件
          </RouterLink>
        </div>
      </aside>
    </div>

    <RecognitionDetailDrawer
      v-model:open="drawerOpen"
      :event="activeEvent"
      :audio-events="audioPool"
      @reviewed="onReviewed"
    />
  </div>
</template>
