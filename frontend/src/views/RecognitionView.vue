<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useDebounceFn } from '@vueuse/core'
import {
  AudioLines,
  Lock,
  Search,
  Settings2,
  SlidersHorizontal,
} from 'lucide-vue-next'
import { api } from '@/api'
import type { BehaviorCategory, RecognitionEvent, VideoSource } from '@/types'
import PageHeader from '@/components/PageHeader.vue'
import PanelCard from '@/components/PanelCard.vue'
import DataTable, { type DataColumn } from '@/components/DataTable.vue'
import FilterBar from '@/components/FilterBar.vue'
import Pagination from '@/components/Pagination.vue'
import TimeRangePicker from '@/components/TimeRangePicker.vue'
import AppInput from '@/components/ui/AppInput.vue'
import AppSelect from '@/components/ui/AppSelect.vue'
import AppButton from '@/components/ui/AppButton.vue'
import AppModal from '@/components/ui/AppModal.vue'
import AppTag from '@/components/ui/AppTag.vue'
import StatusIndicator from '@/components/StatusIndicator.vue'
import RecognitionDetailDrawer from '@/components/RecognitionDetailDrawer.vue'
import { formatDuration, formatTime, formatDateTime } from '@/utils/format'
import { recognitionStatusMeta } from '@/utils/status'
import { categoryPalette } from '@/utils/category'
import { presetRange, type TimeRange } from '@/utils/timeRange'
import { useUiStore } from '@/stores/ui'

const ui = useUiStore()

const columns: DataColumn[] = [
  { key: 'startedAt', label: '发生时间', width: '132px' },
  { key: 'categoryName', label: '行为类别', width: '128px' },
  { key: 'confidence', label: '置信度', width: '132px' },
  { key: 'durationSec', label: '持续时长', width: '104px' },
  { key: 'sourceName', label: '视频来源' },
  { key: 'audio', label: '关联音频', width: '96px' },
  { key: 'status', label: '识别状态', width: '96px' },
  { key: 'actions', label: '', width: '72px', align: 'right' },
]

const categories = ref<BehaviorCategory[]>([])
const sources = ref<VideoSource[]>([])
const events = ref<RecognitionEvent[]>([])
const total = ref(0)
const loading = ref(true)
const page = ref(1)
const pageSize = 10
const range = ref<TimeRange>(presetRange('7d'))

const filters = reactive({
  search: '',
  categoryCode: '',
  sourceId: '',
  status: '',
  minConfidence: '',
})

const drawerOpen = ref(false)
const activeEvent = ref<RecognitionEvent | null>(null)
const categoryModal = ref(false)

const categoryOptions = computed(() => [
  { label: '全部类别', value: '' },
  ...categories.value
    .filter((c) => c.state === 'configured')
    .map((c) => ({ label: c.name, value: c.code })),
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
  { label: '识别中', value: 'processing' },
]

const confidenceOptions = [
  { label: '全部置信度', value: '' },
  { label: '≥ 90%', value: '0.9' },
  { label: '≥ 80%', value: '0.8' },
  { label: '≥ 70%', value: '0.7' },
]

async function load() {
  loading.value = true
  try {
    const result = await api.listEvents({
      search: filters.search || undefined,
      categoryCode: filters.categoryCode || undefined,
      sourceId: filters.sourceId || undefined,
      status: filters.status || undefined,
      minConfidence: filters.minConfidence ? Number(filters.minConfidence) : undefined,
      from: range.value.from,
      to: range.value.to,
      page: page.value,
      pageSize,
    })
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

watch(
  () => [filters.categoryCode, filters.sourceId, filters.status, filters.minConfidence],
  () => {
    page.value = 1
    load()
  },
)

watch(range, () => {
  page.value = 1
  load()
})

watch(page, load)

onMounted(async () => {
  const [cats, srcs] = await Promise.all([api.listCategories(), api.listSources()])
  categories.value = cats
  sources.value = srcs
  await Promise.all([load(), loadDensity()])
})

function reset() {
  filters.search = ''
  filters.categoryCode = ''
  filters.sourceId = ''
  filters.status = ''
  filters.minConfidence = ''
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

function configureSlot(category: BehaviorCategory) {
  ui.notify(`「${category.name}」尚未确认`, {
    description: '保留 12 个类别槽位，需业务方确认类别定义后再启用。',
    tone: 'warn',
  })
}

const configured = computed(() => categories.value.filter((c) => c.state === 'configured'))

/** 今日识别密度：按小时聚合，用于观察照护高峰时段 */
const dayEvents = ref<RecognitionEvent[]>([])
const density = computed(() => {
  const buckets = Array.from({ length: 24 }, () => ({
    total: 0,
    parts: [] as { code: string; count: number }[],
  }))
  dayEvents.value.forEach((event) => {
    const hour = new Date(event.startedAt).getHours()
    const bucket = buckets[hour]
    bucket.total += 1
    const part = bucket.parts.find((p) => p.code === event.categoryCode)
    if (part) part.count += 1
    else bucket.parts.push({ code: event.categoryCode, count: 1 })
  })
  return buckets
})
const densityTotal = computed(() => density.value.reduce((sum, bucket) => sum + bucket.total, 0))
const densityMax = computed(() => Math.max(1, ...density.value.map((bucket) => bucket.total)))
const hourTicks = [0, 4, 8, 12, 16, 20]

async function loadDensity() {
  const start = new Date()
  start.setHours(0, 0, 0, 0)
  const result = await api.listEvents({
    from: start.toISOString(),
    to: new Date().toISOString(),
    pageSize: 200,
  })
  dayEvents.value = result.items
}
</script>

<template>
  <div class="mx-auto max-w-[1600px]">
    <PageHeader
      eyebrow="Behavior Recognition"
      title="护理行为识别"
      description="系统识别到的照护行为结果。"
    >
      <template #actions>
        <AppButton size="sm" @click="categoryModal = true">
          <template #icon><Settings2 class="h-3.5 w-3.5" /></template>
          类别配置
        </AppButton>
      </template>
    </PageHeader>

    <!-- 类别槽位矩阵 -->
    <PanelCard
      class="mt-4"
      title="行为类别"
    >
      <template #actions>
        <AppTag tone="neutral"><Lock class="h-3 w-3" />待配置类别不产生识别结果</AppTag>
      </template>
      <div class="grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-6">
        <button
          v-for="category in categories"
          :key="category.code"
          class="rounded-sm border px-2.5 py-2 text-left transition-all duration-150"
          :class="
            category.state === 'configured'
              ? 'border-line bg-surface hover:border-brand-500/40 hover:shadow-xs'
              : 'border-dashed border-line-strong/70 bg-surface-muted/40 hover:border-line-strong'
          "
          @click="configureSlot(category)"
        >
          <div class="flex items-center justify-between">
            <span class="font-mono text-[10px] text-ink-300">
              {{ String(category.index).padStart(2, '0') }}
            </span>
            <span
              v-if="category.state === 'configured'"
              class="h-1.5 w-1.5 rounded-full"
              :class="categoryPalette(category.code).bar"
            />
            <Lock v-else class="h-3 w-3 text-ink-300" />
          </div>
          <p
            class="mt-1 truncate text-xs"
            :class="category.state === 'configured' ? 'font-medium text-ink-800' : 'text-ink-400'"
          >
            {{ category.name }}
          </p>
          <p class="mt-0.5 text-[10px]" :class="category.state === 'configured' ? 'text-teal-600' : 'text-ink-300'">
            {{ category.state === 'configured' ? '已配置' : '待配置' }}
          </p>
        </button>
      </div>
    </PanelCard>

    <!-- 今日识别分布 -->
    <PanelCard
      class="mt-4"
      title="今日识别分布"
    >
      <template #actions>
        <span class="tnum text-[11px] text-ink-500">今日 {{ densityTotal }} 条</span>
      </template>

      <div class="flex items-end gap-[3px]" style="height: 76px">
        <div
          v-for="(bucket, hour) in density"
          :key="hour"
          class="group flex h-full flex-1 flex-col justify-end gap-[1px]"
          :title="`${String(hour).padStart(2, '0')}:00 · ${bucket.total} 条识别事件`"
        >
          <div
            v-for="part in bucket.parts"
            :key="part.code"
            class="w-full rounded-[1px] opacity-85 transition-opacity group-hover:opacity-100"
            :class="categoryPalette(part.code).bar"
            :style="{ height: `${Math.max(3, (part.count / densityMax) * 100)}%` }"
          />
          <div v-if="!bucket.total" class="h-[2px] w-full rounded-[1px] bg-inset" />
        </div>
      </div>

      <div class="mt-1.5 flex gap-[3px]">
        <div v-for="(_, hour) in density" :key="hour" class="flex-1 text-center">
          <span v-if="hourTicks.includes(hour)" class="font-mono text-[9px] text-ink-300">
            {{ String(hour).padStart(2, '0') }}
          </span>
        </div>
      </div>

      <div class="mt-3 flex flex-wrap items-center gap-x-4 gap-y-1.5 border-t border-line/70 pt-2.5">
        <span v-for="category in configured" :key="category.code" class="flex items-center gap-1.5 text-[11px] text-ink-500">
          <span class="h-1.5 w-1.5 rounded-full" :class="categoryPalette(category.code).bar" />
          {{ category.name }}
        </span>
      </div>
    </PanelCard>

    <div class="mt-4">
      <FilterBar
        :hint="`共 ${total} 条识别结果`"
        @reset="reset"
      >
        <template #search>
          <AppInput v-model="filters.search" placeholder="搜索事件编号、来源、区域" size="sm" prefix-icon>
            <template #prefix><Search class="h-3.5 w-3.5" /></template>
          </AppInput>
        </template>

        <div class="w-[136px]">
          <AppSelect v-model="filters.categoryCode" :options="categoryOptions" size="sm" aria-label="行为类别" />
        </div>
        <div class="w-[150px]">
          <AppSelect v-model="filters.sourceId" :options="sourceOptions" size="sm" aria-label="视频设备" />
        </div>
        <div class="w-[126px]">
          <AppSelect v-model="filters.minConfidence" :options="confidenceOptions" size="sm" aria-label="置信度" />
        </div>
        <div class="w-[120px]">
          <AppSelect v-model="filters.status" :options="statusOptions" size="sm" aria-label="识别状态" />
        </div>
        <TimeRangePicker v-model="range" />

        <template #actions>
          <AppButton size="sm" @click="load">
            <template #icon><SlidersHorizontal class="h-3.5 w-3.5" /></template>
            应用筛选
          </AppButton>
        </template>
      </FilterBar>

      <div class="mt-3 panel px-1 pb-3 pt-1">
        <DataTable
          :columns="columns"
          :rows="events"
          :loading="loading"
          clickable
          :selected-id="activeEvent?.id"
          @row-click="openDetail"
        >
          <template #cell-startedAt="{ row }">
            <div class="tnum">
              <p class="text-[13px] text-ink-800">{{ formatTime(row.startedAt, true) }}</p>
              <p class="text-[11px] text-ink-400">{{ formatDateTime(row.startedAt).slice(0, 10) }}</p>
            </div>
          </template>

          <template #cell-categoryName="{ row }">
            <div class="flex items-center gap-2">
              <span class="h-6 w-[2px] rounded-pill" :class="categoryPalette(row.categoryCode).bar" />
              <div>
                <p class="text-[13px] font-medium text-ink-900">{{ row.categoryName }}</p>
                <p class="font-mono text-[10px] text-ink-300">{{ row.categoryCode }}</p>
              </div>
            </div>
          </template>

          <template #cell-confidence="{ row }">
            <div class="flex items-center gap-2">
              <div class="h-1 w-14 overflow-hidden rounded-pill bg-inset">
                <div
                  class="h-full rounded-pill"
                  :class="
                    row.confidence >= 0.9
                      ? 'bg-ok-500'
                      : row.confidence >= 0.8
                        ? 'bg-teal-500'
                        : row.confidence >= 0.7
                          ? 'bg-warn-500'
                          : 'bg-danger-500'
                  "
                  :style="{ width: `${row.confidence * 100}%` }"
                />
              </div>
              <span class="tnum text-xs text-ink-700">{{ (row.confidence * 100).toFixed(0) }}%</span>
            </div>
          </template>

          <template #cell-durationSec="{ row }">
            <span class="tnum text-xs text-ink-600">{{ formatDuration(row.durationSec) }}</span>
          </template>

          <template #cell-sourceName="{ row }">
            <div>
              <p class="truncate text-[13px] text-ink-800">{{ row.sourceName }}</p>
              <p class="truncate text-[11px] text-ink-400">{{ row.area }}</p>
            </div>
          </template>

          <template #cell-audio="{ row }">
            <AppTag v-if="row.audioEventIds.length" tone="teal">
              <AudioLines class="h-3 w-3" />已关联
            </AppTag>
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

        <div v-if="events.length || loading" class="px-3 pt-2">
          <Pagination v-model:page="page" :total="total" :page-size="pageSize" label="条结果" />
        </div>
      </div>
    </div>

    <RecognitionDetailDrawer v-model:open="drawerOpen" :event="activeEvent" @reviewed="onReviewed" />

    <!-- 类别配置 -->
    <AppModal
      v-model:open="categoryModal"
      title="护理行为类别配置"
      description="系统预留 12 类护理行为。未确认的类别保持待配置状态，不参与识别与统计。"
      size="lg"
    >
      <div class="max-h-[420px] overflow-y-auto rounded-sm border border-line">
        <ul class="divide-y divide-line/70">
          <li
            v-for="category in categories"
            :key="category.code"
            class="flex items-start gap-3 px-3 py-2.5"
          >
            <span class="mt-0.5 font-mono text-[11px] text-ink-300">
              {{ String(category.index).padStart(2, '0') }}
            </span>
            <div class="min-w-0 flex-1">
              <div class="flex items-center gap-2">
                <p class="text-sm font-medium text-ink-900">{{ category.name }}</p>
                <AppTag :tone="category.state === 'configured' ? 'teal' : 'neutral'">
                  {{ category.state === 'configured' ? '已配置' : '待配置' }}
                </AppTag>
              </div>
              <p class="mt-1 text-[11px] leading-5 text-ink-500">{{ category.description }}</p>
            </div>
            <AppButton
              size="sm"
              variant="ghost"
              :disabled="category.state === 'configured'"
              @click="configureSlot(category)"
            >
              {{ category.state === 'configured' ? '已启用' : '待确认' }}
            </AppButton>
          </li>
        </ul>
      </div>
      <template #footer>
        <AppButton size="sm" @click="categoryModal = false">关闭</AppButton>
      </template>
    </AppModal>
  </div>
</template>
