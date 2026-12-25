<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useDebounceFn } from '@vueuse/core'
import { Activity, AudioLines, Download, History, List, RefreshCw, Search } from 'lucide-vue-next'
import { api } from '@/api'
import type { BehaviorCategory, RecognitionEvent, VideoSource } from '@/types'
import PageHeader from '@/components/PageHeader.vue'
import DataTable, { type DataColumn } from '@/components/DataTable.vue'
import FilterBar from '@/components/FilterBar.vue'
import Pagination from '@/components/Pagination.vue'
import TimeRangePicker from '@/components/TimeRangePicker.vue'
import RecognitionDetailDrawer from '@/components/RecognitionDetailDrawer.vue'
import StatusIndicator from '@/components/StatusIndicator.vue'
import DemoBadge from '@/components/DemoBadge.vue'
import AppInput from '@/components/ui/AppInput.vue'
import AppSelect from '@/components/ui/AppSelect.vue'
import AppButton from '@/components/ui/AppButton.vue'
import AppTag from '@/components/ui/AppTag.vue'
import SegmentedControl from '@/components/ui/SegmentedControl.vue'
import { formatDateTime, formatDuration, formatDayLabel, formatTime } from '@/utils/format'
import { recognitionStatusMeta } from '@/utils/status'
import { categoryPalette } from '@/utils/category'
import { presetRange, rangeLabel, type TimeRange } from '@/utils/timeRange'
import { downloadCsv } from '@/utils/export'
import { useUiStore } from '@/stores/ui'

const ui = useUiStore()

const events = ref<RecognitionEvent[]>([])
const categories = ref<BehaviorCategory[]>([])
const sources = ref<VideoSource[]>([])
const total = ref(0)
const loading = ref(true)
const exporting = ref(false)
const page = ref(1)
const pageSize = 12
const view = ref<'table' | 'timeline'>('table')
const range = ref<TimeRange>(presetRange('7d'))
const drawerOpen = ref(false)
const activeEvent = ref<RecognitionEvent | null>(null)

const filters = reactive({
  search: '',
  categoryCode: '',
  sourceId: '',
  status: '',
})

const columns: DataColumn[] = [
  { key: 'startedAt', label: '发生时间', width: '156px' },
  { key: 'categoryName', label: '行为类别', width: '140px' },
  { key: 'confidence', label: '置信度', width: '120px' },
  { key: 'sourceName', label: '视频来源' },
  { key: 'audio', label: '音频关联', width: '96px' },
  { key: 'status', label: '状态', width: '96px' },
  { key: 'actions', label: '', width: '64px', align: 'right' },
]

const categoryOptions = computed(() => [
  { label: '全部类别', value: '' },
  ...categories.value.filter((c) => c.state === 'configured').map((c) => ({ label: c.name, value: c.code })),
])

const sourceOptions = computed(() => [
  { label: '全部视频源', value: '' },
  ...sources.value.map((s) => ({ label: s.name, value: s.id })),
])

const statusOptions = [
  { label: '全部状态', value: '' },
  { label: '已确认', value: 'confirmed' },
  { label: '待复核', value: 'review' },
  { label: '已排除', value: 'invalid' },
]

const query = computed(() => ({
  search: filters.search || undefined,
  categoryCode: filters.categoryCode || undefined,
  sourceId: filters.sourceId || undefined,
  status: filters.status || undefined,
  from: range.value.from,
  to: range.value.to,
  page: page.value,
  pageSize,
}))

async function load() {
  loading.value = true
  try {
    const result = await api.listEvents(query.value)
    events.value = result.items
    total.value = result.total
  } finally {
    loading.value = false
  }
}

const debouncedLoad = useDebounceFn(() => {
  page.value = 1
  load()
}, 280)

watch(() => filters.search, debouncedLoad)
watch(() => [filters.categoryCode, filters.sourceId, filters.status], () => {
  page.value = 1
  load()
})
watch(range, () => {
  page.value = 1
  load()
})
watch(page, load)

onMounted(async () => {
  const [cats, srcs] = await Promise.all([api.listCategories(), api.listSources()])
  categories.value = cats
  sources.value = srcs
  await load()
})

function reset() {
  filters.search = ''
  filters.categoryCode = ''
  filters.sourceId = ''
  filters.status = ''
  range.value = presetRange('7d')
  page.value = 1
  load()
}

function openDetail(event: RecognitionEvent) {
  activeEvent.value = event
  drawerOpen.value = true
}

function onReviewed(updated: RecognitionEvent) {
  events.value = events.value.map((e) => (e.id === updated.id ? updated : e))
}

const grouped = computed(() => {
  const map = new Map<string, RecognitionEvent[]>()
  events.value.forEach((event) => {
    const key = formatDayLabel(event.startedAt)
    if (!map.has(key)) map.set(key, [])
    map.get(key)!.push(event)
  })
  return Array.from(map.entries()).map(([label, items]) => ({ label, items }))
})

async function exportCsv() {
  exporting.value = true
  try {
    const result = await api.listEvents({ ...query.value, page: 1, pageSize: 500 })
    const rows = [
      ['事件编号', '行为类别', '置信度', '开始时间', '结束时间', '持续时长(秒)', '视频来源', '护理区域', '识别状态', '模型版本', '数据来源'],
      ...result.items.map((e) => [
        e.id,
        e.categoryName,
        `${(e.confidence * 100).toFixed(0)}%`,
        formatDateTime(e.startedAt),
        e.endedAt ? formatDateTime(e.endedAt) : '进行中',
        String(e.durationSec ?? ''),
        e.sourceName,
        e.area,
        recognitionStatusMeta[e.status].label,
        e.modelVersion,
        e.origin === 'demo' ? '演示数据' : '真实数据',
      ]),
    ]
    downloadCsv(`护程-识别记录-${rangeLabel(range.value)}.csv`, rows)
    ui.notify('已导出当前筛选结果', {
      description: `共 ${result.items.length} 条记录，文件包含「数据来源」列用于区分演示数据。`,
      tone: 'ok',
    })
  } finally {
    exporting.value = false
  }
}
</script>

<template>
  <div class="mx-auto max-w-[1600px]">
    <PageHeader
      eyebrow="Recognition Records"
      title="识别记录"
      description="历史识别事件的可查询、可追溯视图。支持按时间、类别、视频源筛选，并导出为 CSV。"
    >
      <template #actions>
        <DemoBadge text="演示记录" />
        <AppButton size="sm" @click="load">
          <template #icon><RefreshCw class="h-3.5 w-3.5" /></template>
          刷新
        </AppButton>
        <AppButton size="sm" variant="primary" :loading="exporting" @click="exportCsv">
          <template #icon><Download class="h-3.5 w-3.5" /></template>
          导出 CSV
        </AppButton>
      </template>
    </PageHeader>

    <div class="mt-4">
      <FilterBar :hint="`共 ${total} 条`" @reset="reset">
        <template #search>
          <AppInput v-model="filters.search" placeholder="搜索事件编号、类别、来源" size="sm" prefix-icon>
            <template #prefix><Search class="h-3.5 w-3.5" /></template>
          </AppInput>
        </template>
        <div class="w-[132px]">
          <AppSelect v-model="filters.categoryCode" :options="categoryOptions" size="sm" aria-label="行为类别" />
        </div>
        <div class="w-[150px]">
          <AppSelect v-model="filters.sourceId" :options="sourceOptions" size="sm" aria-label="视频设备" />
        </div>
        <div class="w-[120px]">
          <AppSelect v-model="filters.status" :options="statusOptions" size="sm" aria-label="状态" />
        </div>
        <TimeRangePicker v-model="range" />
        <template #actions>
          <SegmentedControl
            v-model="view"
            :options="[
              { label: '表格', value: 'table' },
              { label: '时间轴', value: 'timeline' },
            ]"
            size="sm"
          />
        </template>
      </FilterBar>

      <!-- 表格视图 -->
      <div v-if="view === 'table'" class="mt-3 panel px-1 pb-4 pt-1">
        <DataTable
          :columns="columns"
          :rows="events"
          :loading="loading"
          clickable
          :selected-id="activeEvent?.id"
          @row-click="openDetail"
        >
          <template #cell-startedAt="{ row }">
            <div>
              <p class="tnum text-[13px] text-ink-800">{{ formatDateTime(row.startedAt) }}</p>
              <p class="mt-0.5 flex items-center gap-1 text-[10px] text-ink-400">
                <AudioLines v-if="row.audioEventIds.length" class="h-2.5 w-2.5 text-teal-600" />
                持续 {{ formatDuration(row.durationSec) }}
              </p>
            </div>
          </template>
          <template #cell-categoryName="{ row }">
            <div class="flex items-center gap-2">
              <span class="h-5 w-[2px] rounded-pill" :class="categoryPalette(row.categoryCode).bar" />
              <span class="text-[13px] text-ink-800">{{ row.categoryName }}</span>
            </div>
          </template>
          <template #cell-confidence="{ row }">
            <div class="flex items-center gap-2">
              <div class="h-1 w-12 overflow-hidden rounded-pill bg-inset">
                <div
                  class="h-full rounded-pill"
                  :class="row.confidence >= 0.9 ? 'bg-ok-500' : row.confidence >= 0.8 ? 'bg-teal-500' : 'bg-warn-500'"
                  :style="{ width: `${row.confidence * 100}%` }"
                />
              </div>
              <span class="tnum text-xs text-ink-700">{{ (row.confidence * 100).toFixed(0) }}%</span>
            </div>
          </template>
          <template #cell-sourceName="{ row }">
            <div>
              <p class="truncate text-[13px] text-ink-800">{{ row.sourceName }}</p>
              <p class="truncate text-[10px] text-ink-400">{{ row.area }}</p>
            </div>
          </template>
          <template #cell-audio="{ row }">
            <AppTag v-if="row.audioEventIds.length" tone="teal">已关联</AppTag>
            <span v-else class="text-xs text-ink-300">—</span>
          </template>
          <template #cell-status="{ row }">
            <StatusIndicator
              :tone="recognitionStatusMeta[row.status].tone"
              :label="recognitionStatusMeta[row.status].label"
              variant="pill"
            />
          </template>
          <template #cell-actions="{ row }">
            <button
              class="rounded-xs px-2 py-1 text-xs text-brand-600 transition-colors hover:bg-brand-50"
              @click.stop="openDetail(row)"
            >
              详情
            </button>
          </template>
        </DataTable>
        <div class="px-3 pt-2">
          <Pagination v-model:page="page" :total="total" :page-size="pageSize" label="条记录" />
        </div>
      </div>

      <!-- 时间轴视图 -->
      <div v-else class="mt-3 panel p-4">
        <div v-if="loading" class="flex flex-col gap-3">
          <div v-for="i in 6" :key="i" class="h-4 w-full rounded-xs shimmer" />
        </div>
        <div v-else class="flex flex-col gap-6">
          <section v-for="group in grouped" :key="group.label">
            <div class="mb-3 flex items-center gap-3">
              <span class="rounded-xs border border-line bg-surface-muted/60 px-2 py-0.5 text-[11px] font-medium text-ink-600">
                {{ group.label }}
              </span>
              <span class="h-px flex-1 bg-line/80" />
              <span class="tnum text-[11px] text-ink-400">{{ group.items.length }} 条</span>
            </div>
            <ol class="relative ml-1 border-l border-line/80 pl-5">
              <li v-for="event in group.items" :key="event.id" class="relative pb-4 last:pb-0">
                <span
                  class="absolute -left-[25px] top-1.5 h-2 w-2 rounded-full border-2 border-canvas"
                  :class="categoryPalette(event.categoryCode).bar"
                />
                <button
                  class="group w-full rounded-md border border-transparent px-2 py-1.5 text-left transition-colors hover:border-line hover:bg-brand-50/40"
                  @click="openDetail(event)"
                >
                  <div class="flex flex-wrap items-center gap-x-3 gap-y-1">
                    <span class="tnum text-xs font-medium text-ink-800">{{ formatTime(event.startedAt, true) }}</span>
                    <span class="text-[13px] font-medium text-ink-900">{{ event.categoryName }}</span>
                    <StatusIndicator
                      :tone="recognitionStatusMeta[event.status].tone"
                      :label="recognitionStatusMeta[event.status].label"
                      size="sm"
                    />
                    <span class="ml-auto flex items-center gap-2 text-[11px] text-ink-400">
                      <AudioLines v-if="event.audioEventIds.length" class="h-3 w-3 text-teal-600" />
                      {{ event.sourceName }}
                      <span class="text-ink-300">·</span>
                      <span class="tnum">{{ (event.confidence * 100).toFixed(0) }}%</span>
                    </span>
                  </div>
                  <p class="mt-0.5 text-[11px] text-ink-400">
                    持续 {{ formatDuration(event.durationSec) }} · {{ event.area }} · {{ event.modelVersion }}
                  </p>
                </button>
              </li>
            </ol>
          </section>
          <p v-if="!grouped.length" class="py-10 text-center text-xs text-ink-400">
            当前筛选条件下没有识别记录
          </p>
          <Pagination v-if="grouped.length" v-model:page="page" :total="total" :page-size="pageSize" label="条记录" />
        </div>
      </div>

      <div class="mt-3 flex flex-wrap items-center gap-x-5 gap-y-2 text-[11px] text-ink-400">
        <span class="flex items-center gap-1.5"><History class="h-3.5 w-3.5" />事件编号全局唯一，可用于追溯原始视频片段</span>
        <span class="flex items-center gap-1.5"><List class="h-3.5 w-3.5" />导出文件包含数据来源列</span>
        <span class="flex items-center gap-1.5"><Activity class="h-3.5 w-3.5" />时间轴按发生日期分组</span>
      </div>
    </div>

    <RecognitionDetailDrawer v-model:open="drawerOpen" :event="activeEvent" @reviewed="onReviewed" />
  </div>
</template>
