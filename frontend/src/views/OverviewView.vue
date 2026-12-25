<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import {
  ArrowUpRight,
  AudioLines,
  ChevronRight,
  CircleDot,
  CloudUpload,
  RefreshCw,
  ScanFace,
  ShieldCheck,
  Video,
} from 'lucide-vue-next'
import { api } from '@/api'
import type { AudioEvent, OverviewPayload, TrendPoint } from '@/types'
import PageHeader from '@/components/PageHeader.vue'
import PanelCard from '@/components/PanelCard.vue'
import StatCard from '@/components/StatCard.vue'
import DemoBadge from '@/components/DemoBadge.vue'
import StatusIndicator from '@/components/StatusIndicator.vue'
import AppTag from '@/components/ui/AppTag.vue'
import AppButton from '@/components/ui/AppButton.vue'
import SegmentedControl from '@/components/ui/SegmentedControl.vue'
import RecognitionEventItem from '@/components/RecognitionEventItem.vue'
import TrendChart from '@/components/charts/TrendChart.vue'
import DonutChart from '@/components/charts/DonutChart.vue'
import Sparkline from '@/components/charts/Sparkline.vue'
import LoadingState from '@/components/LoadingState.vue'
import ErrorState from '@/components/ErrorState.vue'
import { formatBytes, formatDateTime, formatPercent, formatRelative } from '@/utils/format'
import { audioTypeLabel, deviceStatusMeta } from '@/utils/status'

const router = useRouter()

const loading = ref(true)
const error = ref('')
const data = ref<OverviewPayload | null>(null)
const trend = ref<TrendPoint[]>([])
const range = ref<'24h' | '7d' | '30d'>('24h')
const trendLoading = ref(false)
const audioEvents = ref<AudioEvent[]>([])

async function load() {
  loading.value = true
  error.value = ''
  try {
    const [overview, trending, audio] = await Promise.all([
      api.getOverview(),
      api.getTrend(range.value),
      api.listAudioEvents({ pageSize: 3 }),
    ])
    data.value = overview
    trend.value = trending
    audioEvents.value = audio.items
  } catch (e) {
    error.value = e instanceof Error ? e.message : '加载失败'
  } finally {
    loading.value = false
  }
}

async function changeRange(value: string) {
  range.value = value as '24h' | '7d' | '30d'
  trendLoading.value = true
  try {
    trend.value = await api.getTrend(range.value)
  } finally {
    trendLoading.value = false
  }
}

onMounted(load)

const metrics = computed(() => data.value?.metrics)
const cache = computed(() => data.value?.cache)
const sparkData = computed(() => (data.value?.trend ?? []).map((t) => t.recognitions))
const distribution = computed(() => data.value?.distribution ?? [])
const distributionTotal = computed(() => distribution.value.reduce((sum, d) => sum + d.value, 0))

const uptime = computed(() => {
  const hours = metrics.value?.uptimeHours ?? 0
  const days = Math.floor(hours / 24)
  return `${days} 天 ${hours % 24} 小时`
})

const cachePercent = computed(() =>
  cache.value ? Math.round((cache.value.cachedBytes / cache.value.capacityBytes) * 100) : 0,
)

const sources = computed(() => data.value?.sources ?? [])
const onlineCount = computed(
  () => sources.value.filter((s) => s.status === 'online' || s.status === 'degraded').length,
)

const rangeOptions = [
  { label: '24 小时', value: '24h' },
  { label: '7 天', value: '7d' },
  { label: '30 天', value: '30d' },
]
</script>

<template>
  <div class="mx-auto max-w-[1560px]">
    <PageHeader
      eyebrow="Workspace"
      title="系统总览"
      description="当前照护单元的运行态势、识别产出与设备接入情况。所有指标均为演示数据，不代表真实推理结果。"
    >
      <template #actions>
        <AppButton size="sm" :loading="loading" @click="load">
          <template #icon><RefreshCw class="h-3.5 w-3.5" /></template>
          刷新数据
        </AppButton>
        <AppButton size="sm" variant="primary" @click="router.push('/monitor')">
          <template #icon><Video class="h-3.5 w-3.5" /></template>
          进入实时监控
        </AppButton>
      </template>
    </PageHeader>

    <LoadingState v-if="loading" class="mt-8" :rows="6" label="正在载入系统运行数据" />
    <ErrorState v-else-if="error" class="mt-8" :description="error" @retry="load" />

    <template v-else-if="data">
      <!-- 第一行：态势 + 分布 -->
      <div class="mt-5 grid grid-cols-1 gap-4 xl:grid-cols-12">
        <section
          class="relative overflow-hidden rounded-xl bg-brand-800 p-5 text-shell-ink shadow-[0_30px_60px_-46px_rgba(8,26,42,0.8)] xl:col-span-7"
        >
          <div
            class="pointer-events-none absolute inset-0"
            style="background: radial-gradient(80% 70% at 88% 0%, rgba(62,142,128,0.24) 0%, transparent 62%)"
          />
          <div class="pointer-events-none absolute inset-0 grid-noise opacity-80" />

          <header class="relative flex items-start justify-between gap-3">
            <div>
              <p class="text-[10px] font-medium uppercase tracking-[0.2em] text-shell-dim/55">
                System Vitals
              </p>
              <h2 class="mt-1.5 flex items-center gap-2 text-lg font-semibold tracking-tight text-white">
                系统运行态势
              </h2>
            </div>
            <div class="flex shrink-0 items-center gap-2">
              <span
                class="inline-flex items-center gap-1.5 rounded-pill border border-teal-500/30 bg-teal-500/10 px-2.5 py-1 text-[11px] font-medium text-teal-100"
              >
                <span class="h-1.5 w-1.5 animate-pulse-dot rounded-full bg-teal-500" />
                运行中
              </span>
              <DemoBadge tone="dark" />
            </div>
          </header>

          <div class="relative mt-6 flex flex-wrap items-end gap-x-10 gap-y-5">
            <div>
              <p class="text-[11px] text-shell-dim/70">在线视频源</p>
              <p class="mt-1.5 flex items-baseline gap-1.5">
                <span class="tnum text-[34px] font-semibold leading-none tracking-tight text-white">
                  {{ onlineCount }}
                </span>
                <span class="text-xs text-shell-dim/60">/ {{ sources.length }} 路</span>
              </p>
            </div>
            <div class="h-9 w-px bg-white/10" />
            <div>
              <p class="text-[11px] text-shell-dim/70">活跃识别任务</p>
              <p class="mt-1.5 flex items-baseline gap-1.5">
                <span class="tnum text-[34px] font-semibold leading-none tracking-tight text-white">
                  {{ metrics?.activeTasks }}
                </span>
                <span class="text-xs text-shell-dim/60">个</span>
              </p>
            </div>
            <div class="h-9 w-px bg-white/10" />
            <div>
              <p class="text-[11px] text-shell-dim/70">今日识别行为</p>
              <p class="mt-1.5 flex items-baseline gap-1.5">
                <span class="tnum text-[34px] font-semibold leading-none tracking-tight text-white">
                  {{ metrics?.todayRecognitions }}
                </span>
                <span class="text-xs text-shell-dim/60">条</span>
              </p>
            </div>
            <div class="h-9 w-px bg-white/10" />
            <div>
              <p class="text-[11px] text-shell-dim/70">音频事件</p>
              <p class="mt-1.5 flex items-baseline gap-1.5">
                <span class="tnum text-[34px] font-semibold leading-none tracking-tight text-white">
                  {{ metrics?.todayAudioEvents }}
                </span>
                <span class="text-xs text-shell-dim/60">条</span>
              </p>
            </div>
          </div>

          <div class="relative mt-5">
            <Sparkline :data="sparkData" :height="56" />
            <p class="mt-1 text-[10px] tracking-wide text-shell-dim/45">近 24 小时识别行为产出趋势</p>
          </div>

          <footer
            class="relative mt-3 flex flex-wrap items-center gap-x-6 gap-y-2 border-t border-white/[0.09] pt-3 text-[11px] text-shell-dim/75"
          >
            <span class="flex items-center gap-1.5">
              <CircleDot class="h-3 w-3 text-teal-500" />
              边缘节点 1 台在线
            </span>
            <span class="flex items-center gap-1.5">
              <ShieldCheck class="h-3 w-3 text-teal-500" />
              连续运行 {{ uptime }}
            </span>
            <button
              class="ml-auto flex items-center gap-1 text-teal-100/80 transition-colors hover:text-white"
              @click="router.push('/recognition')"
            >
              待复核 {{ metrics?.pendingReview }} 条
              <ChevronRight class="h-3 w-3" />
            </button>
          </footer>
        </section>

        <PanelCard
          class="xl:col-span-5"
          title="行为类型分布"
          subtitle="今日已确认的护理行为占比"
        >
          <template #actions>
            <DemoBadge />
          </template>
          <div class="flex h-full flex-col gap-4 sm:flex-row sm:items-center">
            <div class="w-full sm:w-[46%]">
              <DonutChart :data="distribution" :height="190" />
            </div>
            <ul class="flex flex-1 flex-col gap-3">
              <li v-for="(item, index) in distribution" :key="item.code" class="group">
                <div class="flex items-baseline justify-between gap-2">
                  <span class="flex items-center gap-2 text-xs text-ink-700">
                    <span
                      class="h-1.5 w-1.5 rounded-full"
                      :class="
                        ['bg-brand-600', 'bg-teal-500', 'bg-ink-400', 'bg-line-strong'][index % 4]
                      "
                    />
                    {{ item.name }}
                  </span>
                  <span class="tnum text-xs text-ink-500">
                    {{ item.value }}
                    <span class="text-ink-300">/</span>
                    {{ formatPercent((item.value / distributionTotal) * 100) }}
                  </span>
                </div>
                <div class="mt-1.5 h-1 w-full overflow-hidden rounded-pill bg-inset">
                  <div
                    class="h-full rounded-pill transition-all duration-700"
                    :class="['bg-brand-600', 'bg-teal-500', 'bg-ink-400', 'bg-line-strong'][index % 4]"
                    :style="{ width: `${(item.value / distributionTotal) * 100}%` }"
                  />
                </div>
              </li>
              <li class="mt-1 flex items-center gap-2 rounded-sm border border-dashed border-line-strong/70 px-2.5 py-2">
                <span class="text-[11px] text-ink-400">另有 8 个行为类别待配置</span>
                <RouterLink to="/recognition" class="ml-auto text-[11px] text-brand-600 hover:underline">
                  管理
                </RouterLink>
              </li>
            </ul>
          </div>
        </PanelCard>
      </div>

      <!-- 第二行：趋势 + 视频接入 -->
      <div class="mt-4 grid grid-cols-1 gap-4 xl:grid-cols-12">
        <PanelCard
          class="xl:col-span-7"
          title="近期识别趋势"
          subtitle="识别行为与关联音频事件的产出对比"
        >
          <template #actions>
            <SegmentedControl v-model="range" :options="rangeOptions" size="sm" @update:model-value="changeRange" />
          </template>
          <div :class="trendLoading && 'opacity-60 transition-opacity'">
            <TrendChart :data="trend" :height="232" />
          </div>
          <div class="mt-2 flex items-center gap-5 border-t border-line/70 pt-2.5 text-[11px] text-ink-500">
            <span class="flex items-center gap-1.5">
              <span class="h-2 w-2 rounded-[2px] bg-brand-600/80" />识别行为
            </span>
            <span class="flex items-center gap-1.5">
              <span class="h-[2px] w-4 rounded-pill bg-teal-500" />音频事件
            </span>
            <RouterLink to="/records" class="ml-auto flex items-center gap-0.5 text-brand-600 hover:underline">
              查看识别记录 <ArrowUpRight class="h-3 w-3" />
            </RouterLink>
          </div>
        </PanelCard>

        <PanelCard
          class="xl:col-span-5"
          title="视频接入状态"
          subtitle="按护理区域汇总的视频源实时状态"
          :padded="false"
        >
          <template #actions>
            <RouterLink
              to="/devices/video"
              class="text-[11px] text-brand-600 transition-colors hover:underline"
            >
              设备管理
            </RouterLink>
          </template>
          <ul class="max-h-[316px] overflow-y-auto px-4 pb-3">
            <li
              v-for="source in sources"
              :key="source.id"
              class="flex items-center gap-2.5 border-b border-line/60 py-2.5 last:border-0"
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
              <div class="min-w-0 flex-1">
                <p class="truncate text-xs font-medium text-ink-800">{{ source.name }}</p>
                <p class="truncate text-[10px] text-ink-400">{{ source.area }}</p>
              </div>
              <span class="tnum shrink-0 font-mono text-[10px] text-ink-400">
                {{ source.fps }} FPS
              </span>
              <StatusIndicator
                :tone="deviceStatusMeta[source.status].tone"
                :label="deviceStatusMeta[source.status].label"
                size="sm"
                class="w-[52px] justify-end"
              />
            </li>
          </ul>
        </PanelCard>
      </div>

      <!-- 第三行：最近识别 + 音频/缓存 -->
      <div class="mt-4 grid grid-cols-1 gap-4 xl:grid-cols-12">
        <PanelCard
          class="xl:col-span-7"
          title="最近识别记录"
          subtitle="按发生时间倒序，展示最新识别到的照护行为"
          :padded="false"
        >
          <template #actions>
            <DemoBadge />
            <RouterLink to="/records" class="text-[11px] text-brand-600 hover:underline">全部记录</RouterLink>
          </template>
          <div class="divide-y divide-line/50 px-2 pb-2">
            <RecognitionEventItem
              v-for="event in data.recentEvents"
              :key="event.id"
              :event="event"
              compact
              @select="router.push('/recognition')"
            />
          </div>
        </PanelCard>

        <div class="flex flex-col gap-4 xl:col-span-5">
          <PanelCard title="音频事件" subtitle="环境音频通道 · 采集设备未接入" :padded="false">
            <template #actions>
              <DemoBadge />
            </template>
            <ul class="px-4 pb-3">
              <li
                v-for="event in audioEvents"
                :key="event.id"
                class="flex items-center gap-2.5 border-b border-line/60 py-2.5 last:border-0"
              >
                <span class="flex h-6 w-6 items-center justify-center rounded-xs bg-teal-100/70 text-teal-600">
                  <AudioLines class="h-3 w-3" />
                </span>
                <div class="min-w-0 flex-1">
                  <p class="text-xs font-medium text-ink-800">{{ audioTypeLabel[event.type] }}</p>
                  <p class="text-[10px] text-ink-400">{{ formatRelative(event.occurredAt) }}</p>
                </div>
                <span class="tnum text-[11px] text-ink-600">{{ formatPercent(event.confidence * 100) }}</span>
                <AppTag v-if="event.linkedRecognitionId" tone="teal">已关联</AppTag>
                <AppTag v-else>未关联</AppTag>
              </li>
              <li v-if="audioEvents.length === 0" class="py-3 text-center text-xs text-ink-400">
                暂无音频事件
              </li>
            </ul>
            <div class="flex items-center gap-2 border-t border-line/70 bg-surface-muted/40 px-4 py-2">
              <CloudUpload class="h-3 w-3 text-ink-300" />
              <p class="text-[11px] text-ink-400">音频采集设备尚未配置，事件来自演示数据</p>
              <RouterLink to="/audio" class="ml-auto text-[11px] text-brand-600 hover:underline">详情</RouterLink>
            </div>
          </PanelCard>

          <PanelCard title="数据缓存与同步" :padded="false">
            <template #actions>
              <RouterLink to="/cache" class="text-[11px] text-brand-600 hover:underline">管理</RouterLink>
            </template>
            <div class="px-4 pb-4">
              <div class="flex items-end justify-between">
                <StatCard
                  label="缓存占用"
                  :value="cache ? formatBytes(cache.cachedBytes) : '—'"
                  compact
                  class="flex-1"
                >
                  <p class="mt-1 text-[11px] text-ink-400">
                    上限 {{ cache ? formatBytes(cache.capacityBytes) : '—' }} · {{ cachePercent }}%
                  </p>
                </StatCard>
                <div class="ml-4 flex gap-5 text-right">
                  <div>
                    <p class="text-[11px] text-ink-400">待上传</p>
                    <p class="tnum mt-0.5 text-md font-semibold text-warn-600">{{ cache?.pendingUpload }}</p>
                  </div>
                  <div>
                    <p class="text-[11px] text-ink-400">已上传</p>
                    <p class="tnum mt-0.5 text-md font-semibold text-ink-800">{{ cache?.uploadedToday }}</p>
                  </div>
                </div>
              </div>
              <div class="mt-3 h-1.5 w-full overflow-hidden rounded-pill bg-inset">
                <div
                  class="h-full rounded-pill bg-brand-600 transition-all duration-700"
                  :style="{ width: `${cachePercent}%` }"
                />
              </div>
              <div class="mt-3 flex items-center justify-between text-[11px]">
                <span class="flex items-center gap-1.5 text-ink-500">
                  <span class="h-1.5 w-1.5 rounded-full bg-ok-500" />
                  网络在线 · 自动续传已开启
                </span>
                <span class="text-ink-400">
                  最近同步 {{ cache?.lastSyncAt ? formatDateTime(cache.lastSyncAt) : '—' }}
                </span>
              </div>
            </div>
          </PanelCard>
        </div>
      </div>

      <!-- 底部提示 -->
      <p class="mt-4 flex flex-wrap items-center gap-2 text-[11px] text-ink-400">
        <ScanFace class="h-3.5 w-3.5" />
        当前工作台展示的是前端演示数据层（Mock）内容，真实识别结果将在 ai_engine 接入后由边缘节点推送。
      </p>
    </template>
  </div>
</template>
