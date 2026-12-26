<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import {
  AlertTriangle,
  ArrowRightLeft,
  CloudUpload,
  Database,
  RefreshCw,
  RotateCcw,
  Wifi,
} from 'lucide-vue-next'
import { api } from '@/api'
import type { CacheStatus, SyncBatch } from '@/types'
import PageHeader from '@/components/PageHeader.vue'
import PanelCard from '@/components/PanelCard.vue'
import StatusIndicator from '@/components/StatusIndicator.vue'
import DataTable, { type DataColumn } from '@/components/DataTable.vue'
import LoadingState from '@/components/LoadingState.vue'
import AppButton from '@/components/ui/AppButton.vue'
import AppSwitch from '@/components/ui/AppSwitch.vue'
import AppTag from '@/components/ui/AppTag.vue'
import { formatBytes, formatDateTime, formatRelative } from '@/utils/format'
import { syncStateMeta } from '@/utils/status'
import { useUiStore } from '@/stores/ui'

const ui = useUiStore()

const cache = ref<CacheStatus | null>(null)
const batches = ref<SyncBatch[]>([])
const loading = ref(true)
const syncing = ref(false)
const progress = ref(0)
const retryingId = ref<string | null>(null)

let timer: number | undefined

const columns: DataColumn[] = [
  { key: 'id', label: '批次编号', width: '132px' },
  { key: 'createdAt', label: '创建时间', width: '156px' },
  { key: 'recordCount', label: '记录数', width: '88px', align: 'right' },
  { key: 'sizeBytes', label: '数据量', width: '96px', align: 'right' },
  { key: 'state', label: '状态', width: '96px' },
  { key: 'attempts', label: '尝试次数', width: '88px', align: 'center' },
  { key: 'actions', label: '', width: '80px', align: 'right' },
]

async function load() {
  loading.value = true
  try {
    const [status, list] = await Promise.all([api.getCacheStatus(), api.listSyncBatches()])
    cache.value = status
    batches.value = list
  } finally {
    loading.value = false
  }
}

onMounted(load)
onBeforeUnmount(() => window.clearInterval(timer))

const capacityPercent = computed(() =>
  cache.value ? Math.round((cache.value.cachedBytes / cache.value.capacityBytes) * 100) : 0,
)

const failures = computed(() => batches.value.filter((b) => b.state === 'failed'))

async function triggerSync() {
  if (syncing.value) return
  syncing.value = true
  progress.value = 0
  timer = window.setInterval(() => {
    progress.value = Math.min(94, progress.value + Math.random() * 12)
  }, 160)
  try {
    const result = await api.triggerSync()
    progress.value = 100
    cache.value = await api.getCacheStatus()
    batches.value = await api.listSyncBatches()
    ui.notify('同步完成', {
      description: `本次补传 ${result.uploaded} 条记录，剩余待上传 ${result.remaining} 条。`,
      tone: 'ok',
    })
  } finally {
    window.clearInterval(timer)
    syncing.value = false
    window.setTimeout(() => (progress.value = 0), 600)
  }
}

async function retry(batch: SyncBatch) {
  retryingId.value = batch.id
  try {
    await api.retryBatch(batch.id)
    await load()
    ui.notify('重试成功', { description: `${batch.id} 已重新上传。`, tone: 'ok' })
  } finally {
    retryingId.value = null
  }
}

async function toggleAuto(value: boolean) {
  await api.setAutoResume(value)
  if (cache.value) cache.value = { ...cache.value, autoResume: value }
  ui.notify(value ? '已开启自动续传' : '已关闭自动续传', {
    description: value
      ? '网络恢复后系统将自动补传本地缓存数据。'
      : '关闭后需要手动触发同步，缓存数据会持续占用本地空间。',
    tone: value ? 'ok' : 'warn',
  })
}

const storageBreakdown = [
  { label: '识别事件', value: 0.62, tone: 'bg-brand-600' },
  { label: '音频事件', value: 0.21, tone: 'bg-teal-500' },
  { label: '运行日志', value: 0.17, tone: 'bg-line-strong' },
]
</script>

<template>
  <div class="mx-auto max-w-[1600px]">
    <PageHeader
      eyebrow="Cache & Sync"
      title="数据缓存与续传"
      description="网络中断期间的本地缓存状态与恢复后的自动补传机制。"
    >
      <template #actions>
        <AppButton size="sm" @click="load">
          <template #icon><RefreshCw class="h-3.5 w-3.5" /></template>
          刷新
        </AppButton>
        <AppButton size="sm" variant="primary" :loading="syncing" @click="triggerSync">
          <template #icon><CloudUpload class="h-3.5 w-3.5" /></template>
          手动同步
        </AppButton>
      </template>
    </PageHeader>

    <LoadingState v-if="loading" class="mt-8" :rows="4" label="正在读取缓存状态" />

    <template v-else-if="cache">
      <!-- 同步状态 + 存储 -->
      <div class="mt-4 grid grid-cols-1 gap-4 xl:grid-cols-12">
        <section class="relative overflow-hidden rounded-xl bg-brand-800 p-5 text-shell-ink xl:col-span-8">
          <div
            class="pointer-events-none absolute inset-0"
            style="background: radial-gradient(85% 80% at 92% 0%, rgba(62,142,128,0.22) 0%, transparent 60%)"
          />
          <header class="relative flex items-start justify-between gap-3">
            <div>
              <p class="text-[10px] font-medium uppercase tracking-[0.2em] text-shell-dim/55">Sync Channel</p>
              <h2 class="mt-1.5 text-lg font-semibold text-white">上行同步通道</h2>
            </div>
            <span
              class="inline-flex items-center gap-1.5 rounded-pill border px-2.5 py-1 text-[11px] font-medium"
              :class="
                cache.networkState === 'online'
                  ? 'border-ok-500/50 bg-ok-500/20 text-ok-300'
                  : 'border-warn-500/50 bg-warn-500/20 text-warn-300'
              "
            >
              <span
                class="h-1.5 w-1.5 rounded-full"
                :class="cache.networkState === 'online' ? 'bg-ok-500 animate-pulse-dot' : 'bg-warn-500'"
              />
              {{ cache.networkState === 'online' ? '网络在线' : '网络受限' }}
            </span>
          </header>

          <div class="relative mt-5 grid grid-cols-2 gap-5 sm:grid-cols-4">
            <div>
              <p class="text-[11px] text-shell-dim/70">待上传</p>
              <p class="tnum mt-1 text-2xl font-semibold text-white">{{ cache.pendingUpload }}</p>
            </div>
            <div>
              <p class="text-[11px] text-shell-dim/70">今日已上传</p>
              <p class="tnum mt-1 text-2xl font-semibold text-white">{{ cache.uploadedToday }}</p>
            </div>
            <div>
              <p class="text-[11px] text-shell-dim/70">本地缓存</p>
              <p class="tnum mt-1 text-2xl font-semibold text-white">{{ cache.cachedRecords }}</p>
            </div>
            <div>
              <p class="text-[11px] text-shell-dim/70">同步失败</p>
              <p class="tnum mt-1 text-2xl font-semibold" :class="cache.failedCount ? 'text-warn-500' : 'text-white'">
                {{ cache.failedCount }}
              </p>
            </div>
          </div>

          <div class="relative mt-5">
            <div class="mb-1.5 flex items-center justify-between text-[11px]">
              <span class="text-shell-dim/70">
                {{ syncing ? '正在补传本地缓存…' : `最近同步 ${cache.lastSyncAt ? formatRelative(cache.lastSyncAt) : '—'}` }}
              </span>
              <span class="tnum text-white/80">{{ Math.round(progress) }}%</span>
            </div>
            <div class="h-1.5 w-full overflow-hidden rounded-pill bg-white/10">
              <div
                class="h-full rounded-pill bg-teal-500 transition-all duration-300"
                :style="{ width: `${syncing ? progress : 100}%`, opacity: syncing ? 1 : 0.35 }"
              />
            </div>
          </div>

          <footer class="relative mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-white/[0.09] pt-3">
            <div class="flex items-center gap-2.5">
              <span class="text-[11px] text-shell-dim/75">自动续传</span>
              <AppSwitch
                :model-value="cache.autoResume"
                size="sm"
                label="自动续传"
                @update:model-value="toggleAuto"
              />
              <span class="text-[11px]" :class="cache.autoResume ? 'text-teal-300' : 'text-warn-300'">
                {{ cache.autoResume ? '已开启' : '已关闭' }}
              </span>
            </div>
            <div class="flex items-center gap-3 text-[11px] text-white/75">
              <span class="flex items-center gap-1.5"><Wifi class="h-3 w-3" />上行链路正常</span>
              <span class="flex items-center gap-1.5"><ArrowRightLeft class="h-3 w-3" />断点续传已启用</span>
            </div>
          </footer>
        </section>

        <PanelCard class="xl:col-span-4" title="缓存空间">
          <template #actions>
            <AppTag tone="neutral">{{ capacityPercent }}% 已用</AppTag>
          </template>
          <div class="flex items-baseline gap-1.5">
            <span class="tnum text-2xl font-semibold text-ink-900">{{ formatBytes(cache.cachedBytes) }}</span>
            <span class="text-xs text-ink-400">/ {{ formatBytes(cache.capacityBytes) }}</span>
          </div>
          <div class="mt-2.5 flex h-2 w-full overflow-hidden rounded-pill bg-inset">
            <div class="h-full bg-brand-600" :style="{ width: `${capacityPercent * 0.62}%` }" />
            <div class="h-full bg-teal-500" :style="{ width: `${capacityPercent * 0.21}%` }" />
            <div class="h-full bg-line-strong" :style="{ width: `${capacityPercent * 0.17}%` }" />
          </div>
          <ul class="mt-3 flex flex-col gap-2">
            <li v-for="item in storageBreakdown" :key="item.label" class="flex items-center justify-between text-xs">
              <span class="flex items-center gap-2 text-ink-600">
                <span class="h-1.5 w-1.5 rounded-full" :class="item.tone" />
                {{ item.label }}
              </span>
              <span class="tnum text-ink-500">{{ Math.round(capacityPercent * item.value) }}%</span>
            </li>
          </ul>
        </PanelCard>
      </div>

      <!-- 队列 + 策略 + 失败 + 机制 -->
      <div class="mt-4 grid grid-cols-1 gap-4 xl:grid-cols-12">
        <div class="flex flex-col gap-4 xl:col-span-8">
        <PanelCard
          title="同步批次队列"
          :padded="false"
        >
          <template #actions>
            <AppButton size="sm" variant="ghost" :loading="syncing" @click="triggerSync">
              立即补传
            </AppButton>
          </template>
          <div class="px-1">
            <DataTable :columns="columns" :rows="batches" dense>
              <template #cell-id="{ row }">
                <span class="font-mono text-[11px] text-ink-700">{{ row.id }}</span>
              </template>
              <template #cell-createdAt="{ row }">
                <span class="tnum text-[11px] text-ink-600">{{ formatDateTime(row.createdAt) }}</span>
              </template>
              <template #cell-recordCount="{ row }">
                <span class="tnum text-xs text-ink-800">{{ row.recordCount }}</span>
              </template>
              <template #cell-sizeBytes="{ row }">
                <span class="tnum text-[11px] text-ink-600">{{ formatBytes(row.sizeBytes) }}</span>
              </template>
              <template #cell-state="{ row }">
                <StatusIndicator
                  :tone="syncStateMeta[row.state].tone"
                  :label="syncStateMeta[row.state].label"
                  variant="pill"
                />
              </template>
              <template #cell-attempts="{ row }">
                <span class="tnum text-[11px] text-ink-500">{{ row.attempts }}</span>
              </template>
              <template #cell-actions="{ row }">
                <button
                  v-if="row.state === 'failed'"
                  class="inline-flex items-center gap-1 rounded-xs px-1.5 py-1 text-[11px] text-brand-600 transition-colors hover:bg-brand-50 disabled:opacity-50"
                  :disabled="retryingId === row.id"
                  @click="retry(row)"
                >
                  <RotateCcw class="h-3 w-3" />
                  重试
                </button>
                <span v-else class="text-[11px] text-ink-300">—</span>
              </template>
            </DataTable>
          </div>
        </PanelCard>

        <PanelCard title="同步统计">
          <dl class="grid grid-cols-3 gap-4 text-center">
            <div class="rounded-sm bg-surface-muted/50 px-3 py-3">
              <p class="tnum text-xl font-semibold text-ink-900">{{ batches.length }}</p>
              <p class="mt-1 text-[11px] text-ink-500">总批次数</p>
            </div>
            <div class="rounded-sm bg-surface-muted/50 px-3 py-3">
              <p class="tnum text-xl font-semibold text-ok-600">{{ batches.filter(b => b.state === 'uploaded').length }}</p>
              <p class="mt-1 text-[11px] text-ink-500">已上传</p>
            </div>
            <div class="rounded-sm bg-surface-muted/50 px-3 py-3">
              <p class="tnum text-xl font-semibold text-warn-600">{{ batches.filter(b => b.state === 'failed').length }}</p>
              <p class="mt-1 text-[11px] text-ink-500">失败待重试</p>
            </div>
          </dl>
        </PanelCard>
        </div>

        <div class="flex flex-col gap-4 xl:col-span-4">
          <PanelCard title="同步失败记录" :subtitle="`${failures.length} 个批次待处理`">
            <ul v-if="failures.length" class="flex flex-col gap-2">
              <li
                v-for="batch in failures"
                :key="batch.id"
                class="rounded-sm border border-danger-500/20 bg-danger-100/40 px-2.5 py-2"
              >
                <div class="flex items-center justify-between">
                  <span class="font-mono text-[11px] text-ink-800">{{ batch.id }}</span>
                  <span class="text-[10px] text-ink-400">{{ formatRelative(batch.createdAt) }}</span>
                </div>
                <p class="mt-1 flex items-start gap-1 text-[11px] leading-5 text-danger-600">
                  <AlertTriangle class="mt-0.5 h-3 w-3 shrink-0" />
                  {{ batch.error }}
                </p>
                <div class="mt-1.5 flex items-center justify-between">
                  <span class="text-[10px] text-ink-400">{{ batch.recordCount }} 条 · {{ formatBytes(batch.sizeBytes) }}</span>
                  <button
                    class="inline-flex items-center gap-1 text-[11px] text-brand-600 hover:underline disabled:opacity-50"
                    :disabled="retryingId === batch.id"
                    @click="retry(batch)"
                  >
                    <RotateCcw class="h-3 w-3" />重试
                  </button>
                </div>
              </li>
            </ul>
            <p v-else class="flex items-center gap-1.5 text-xs text-ink-400">
              <Database class="h-3.5 w-3.5" />暂无失败记录
            </p>
          </PanelCard>

          <PanelCard title="续传机制">
            <ol class="flex flex-col gap-3">
              <li class="flex gap-2.5">
                <span class="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-brand-50 text-[10px] font-medium text-brand-700">1</span>
                <p class="text-[11px] leading-5 text-ink-600">识别结果先写入边缘节点本地 SQLite 缓存，不依赖网络可用性。</p>
              </li>
              <li class="flex gap-2.5">
                <span class="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-brand-50 text-[10px] font-medium text-brand-700">2</span>
                <p class="text-[11px] leading-5 text-ink-600">网络恢复后按批次与时间顺序补传，失败批次指数退避重试。</p>
              </li>
              <li class="flex gap-2.5">
                <span class="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-brand-50 text-[10px] font-medium text-brand-700">3</span>
                <p class="text-[11px] leading-5 text-ink-600">服务端以事件编号去重，重复上传不会产生重复记录。</p>
              </li>
            </ol>
          </PanelCard>

          <PanelCard title="缓存策略">
            <template #actions>
              <AppTag tone="neutral">只读摘要</AppTag>
            </template>
            <dl class="divide-y divide-line/70">
              <div class="flex items-center justify-between py-2 text-xs">
                <dt class="text-ink-500">缓存位置</dt>
                <dd class="font-mono text-[11px] text-ink-700">edge-node / data/cache</dd>
              </div>
              <div class="flex items-center justify-between py-2 text-xs">
                <dt class="text-ink-500">容量上限</dt>
                <dd class="tnum text-[11px] text-ink-700">{{ formatBytes(cache.capacityBytes) }}</dd>
              </div>
              <div class="flex items-center justify-between py-2 text-xs">
                <dt class="text-ink-500">数据保留</dt>
                <dd class="text-[11px] text-ink-700">30 天（可在系统设置调整）</dd>
              </div>
              <div class="flex items-center justify-between py-2 text-xs">
                <dt class="text-ink-500">去重策略</dt>
                <dd class="text-[11px] text-ink-700">按事件编号去重，重复上传不产生重复记录</dd>
              </div>
              <div class="flex items-center justify-between py-2 text-xs">
                <dt class="text-ink-500">失败重试</dt>
                <dd class="text-[11px] text-ink-700">指数退避 · 最多 3 次</dd>
              </div>
            </dl>
          </PanelCard>
        </div>
      </div>
    </template>
  </div>
</template>
