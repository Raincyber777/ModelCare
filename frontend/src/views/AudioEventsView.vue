<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { AudioLines, Link2, Mic, Pause, Play, Plus, Radio, TriangleAlert } from 'lucide-vue-next'
import { api } from '@/api'
import type { AudioEvent, AudioInput } from '@/types'
import PageHeader from '@/components/PageHeader.vue'
import PanelCard from '@/components/PanelCard.vue'
import AudioWaveform from '@/components/AudioWaveform.vue'
import DataTable, { type DataColumn } from '@/components/DataTable.vue'
import Pagination from '@/components/Pagination.vue'
import StatusIndicator from '@/components/StatusIndicator.vue'
import EmptyState from '@/components/EmptyState.vue'
import AppButton from '@/components/ui/AppButton.vue'
import AppTag from '@/components/ui/AppTag.vue'
import AppModal from '@/components/ui/AppModal.vue'
import AppSelect from '@/components/ui/AppSelect.vue'
import AppInput from '@/components/ui/AppInput.vue'
import { formatPercent, formatTime, formatRelative } from '@/utils/format'
import { audioTypeLabel, recognitionStatusMeta } from '@/utils/status'
import { sampleEnvelope } from '@/utils/waveform'
import { useUiStore } from '@/stores/ui'

const ui = useUiStore()

const inputs = ref<AudioInput[]>([])
const events = ref<AudioEvent[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = 8
const loading = ref(true)
const typeFilter = ref('')
const linkedFilter = ref('all')
const playing = ref(false)
const progress = ref(0)
const showDemoWave = ref(true)
const inputModal = ref(false)
const detailOpen = ref(false)
const activeEvent = ref<AudioEvent | null>(null)

let playTimer: number | undefined

const typeOptions = [
  { label: '全部类型', value: '' },
  { label: '呼叫', value: 'call' },
  { label: '水声', value: 'water' },
  { label: '碰撞声', value: 'impact' },
]

const linkedOptions = [
  { label: '全部关联状态', value: 'all' },
  { label: '已关联视频事件', value: 'linked' },
  { label: '未关联', value: 'unlinked' },
]

const columns: DataColumn[] = [
  { key: 'occurredAt', label: '发生时间', width: '120px' },
  { key: 'type', label: '事件类型', width: '120px' },
  { key: 'confidence', label: '置信度', width: '120px' },
  { key: 'linked', label: '关联识别事件' },
  { key: 'status', label: '状态', width: '92px' },
  { key: 'actions', label: '', width: '64px', align: 'right' },
]

async function loadEvents() {
  loading.value = true
  try {
    const result = await api.listAudioEvents({
      type: typeFilter.value || undefined,
      linked: linkedFilter.value as 'all' | 'linked' | 'unlinked',
      page: page.value,
      pageSize,
    })
    events.value = result.items
    total.value = result.total
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  inputs.value = await api.listAudioInputs()
  await loadEvents()
})

onBeforeUnmount(() => window.clearInterval(playTimer))

watch(typeFilter, () => {
  page.value = 1
  loadEvents()
})

watch(linkedFilter, () => {
  page.value = 1
  loadEvents()
})

watch(page, loadEvents)

function togglePlay() {
  if (!showDemoWave.value) {
    ui.notify('未接入音频输入', {
      description: '当前没有可播放的音频通道，示例波形仅用于界面展示。',
      tone: 'warn',
    })
    return
  }
  playing.value = !playing.value
  if (playing.value) {
    if (progress.value >= 1) progress.value = 0
    playTimer = window.setInterval(() => {
      progress.value = Math.min(1, progress.value + 0.012)
      if (progress.value >= 1) {
        playing.value = false
        window.clearInterval(playTimer)
      }
    }, 90)
  } else {
    window.clearInterval(playTimer)
  }
}

const bars = computed(() => sampleEnvelope(112, 17, showDemoWave.value))

/** 频段能量：由当前示例波形分段求均值得到，不引入额外虚构数据 */
const bands = computed(() => {
  const list = bars.value
  if (!list.length) return []
  const third = Math.floor(list.length / 3)
  const avg = (arr: number[]) => Math.round((arr.reduce((sum, v) => sum + v, 0) / Math.max(1, arr.length)) * 100)
  return [
    { label: '低频 · 0–250 Hz', value: avg(list.slice(0, third)) },
    { label: '中频 · 250–2k Hz', value: avg(list.slice(third, third * 2)) },
    { label: '高频 · 2k–8k Hz', value: avg(list.slice(third * 2)) },
  ]
})

const input = computed(() => inputs.value[0])
const sampleRate = computed(() => (input.value?.sampleRate ? `${input.value.sampleRate / 1000} kHz` : '未配置'))

const audioTaxonomy = [
  { name: '呼叫', key: 'call', state: 'confirmed' },
  { name: '水声', key: 'water', state: 'confirmed' },
  { name: '碰撞声', key: 'impact', state: 'confirmed' },
  { name: '待确认类别 04', key: 'slot-4', state: 'pending' },
  { name: '待确认类别 05', key: 'slot-5', state: 'pending' },
]

const linkedEvent = computed(() => activeEvent.value?.linkedRecognitionId ?? null)
</script>

<template>
  <div class="mx-auto max-w-[1600px]">
    <PageHeader
      eyebrow="Audio Events"
      title="音频事件"
      description="环境音频通道的事件识别与音视频关联。"
    >
      <template #actions>
        <AppButton size="sm" variant="primary" @click="inputModal = true">
          <template #icon><Plus class="h-3.5 w-3.5" /></template>
          接入音频设备
        </AppButton>
      </template>
    </PageHeader>

    <div class="mt-4 grid grid-cols-1 gap-4 xl:grid-cols-[minmax(0,1fr)_360px]">
      <div class="flex flex-col gap-4">
        <!-- 输入状态 -->
        <PanelCard title="音频输入状态">
          <template #actions>
            <StatusIndicator tone="idle" label="未接入" variant="pill" />
          </template>
          <div class="flex flex-wrap items-center gap-4">
            <div class="flex min-w-[240px] flex-1 items-center gap-3 rounded-md border border-dashed border-line-strong/70 bg-surface-muted/40 px-3.5 py-3">
              <span class="flex h-9 w-9 items-center justify-center rounded-sm border border-line bg-surface text-ink-300">
                <Mic class="h-4 w-4" />
              </span>
              <div class="min-w-0">
                <p class="text-sm font-medium text-ink-800">{{ input?.name ?? '音频输入设备未配置' }}</p>
                <p class="mt-0.5 text-[11px] text-ink-400">
                  {{ input?.kind ?? '未检测到采集设备' }} · 采样率 {{ sampleRate }}
                </p>
              </div>
              <AppButton size="sm" class="ml-auto" @click="inputModal = true">配置</AppButton>
            </div>

            <dl class="grid flex-1 grid-cols-3 gap-4 text-xs">
              <div>
                <dt class="text-ink-400">通道数</dt>
                <dd class="tnum mt-1 font-medium text-ink-800">{{ input?.channels ?? '—' }}</dd>
              </div>
              <div>
                <dt class="text-ink-400">采集状态</dt>
                <dd class="mt-1 flex items-center gap-1.5 font-medium text-ink-500">
                  <span class="h-1.5 w-1.5 rounded-full bg-idle-500" />
                  未采集
                </dd>
              </div>
              <div>
                <dt class="text-ink-400">最近事件</dt>
                <dd class="tnum mt-1 font-medium text-ink-800">
                  {{ events[0] ? formatRelative(events[0].occurredAt) : '—' }}
                </dd>
              </div>
            </dl>
          </div>
        </PanelCard>

        <!-- 波形 -->
        <PanelCard title="音频波形">
          <template #actions>
            <div class="flex items-center gap-1.5">
              <AppTag v-if="!showDemoWave" tone="warn">示例已隐藏</AppTag>
              <AppButton size="sm" variant="ghost" @click="showDemoWave = !showDemoWave">
                {{ showDemoWave ? '隐藏示例' : '查看示例' }}
              </AppButton>
              <button
                class="flex h-8 w-8 items-center justify-center rounded-sm border border-line text-ink-600 transition-colors hover:border-line-strong hover:text-ink-900 disabled:opacity-40"
                :disabled="!showDemoWave"
                @click="togglePlay"
              >
                <Pause v-if="playing" class="h-3.5 w-3.5" />
                <Play v-else class="h-3.5 w-3.5" />
              </button>
            </div>
          </template>

          <div v-if="showDemoWave">
            <div class="flex items-center justify-between pb-1.5 text-[10px] text-ink-400">
              <span class="flex items-center gap-1">
                <Radio class="h-3 w-3" /> CH-01 · 环境音频
              </span>
              <span class="tnum font-mono">{{ (progress * 8).toFixed(1) }}s / 8.0s</span>
            </div>
            <AudioWaveform
              :bars="bars"
              :playing="playing"
              :progress="progress"
              :height="136"
              demo
            />
            <div class="mt-1.5 flex items-center justify-between font-mono text-[10px] text-ink-300">
              <span>-4.0s</span>
              <span>-2.0s</span>
              <span>0.0s</span>
              <span>+2.0s</span>
              <span>+4.0s</span>
            </div>
            <div class="mt-3 grid grid-cols-2 gap-3 text-xs sm:grid-cols-4">
              <div class="rounded-sm bg-surface-muted/60 px-2.5 py-2">
                <p class="text-[10px] text-ink-400">采样率</p>
                <p class="tnum mt-0.5 font-medium text-ink-800">{{ sampleRate }}</p>
              </div>
              <div class="rounded-sm bg-surface-muted/60 px-2.5 py-2">
                <p class="text-[10px] text-ink-400">位深</p>
                <p class="mt-0.5 font-medium text-ink-800">16 bit</p>
              </div>
              <div class="rounded-sm bg-surface-muted/60 px-2.5 py-2">
                <p class="text-[10px] text-ink-400">事件窗口</p>
                <p class="tnum mt-0.5 font-medium text-ink-800">2.0 s</p>
              </div>
              <div class="rounded-sm bg-surface-muted/60 px-2.5 py-2">
                <p class="text-[10px] text-ink-400">识别模型</p>
                <p class="mt-0.5 font-medium text-ink-800">未加载</p>
              </div>
            </div>

            <!-- 频段能量 -->
            <div class="mt-3 rounded-sm border border-line/70 bg-surface-muted/30 px-3 py-2.5">
              <div class="mb-2 flex items-center justify-between">
                <p class="text-[11px] font-medium text-ink-700">频段能量 · 示例</p>
                <span class="text-[10px] text-ink-400">由当前示例波形计算，非真实采集</span>
              </div>
              <div class="flex flex-col gap-1.5">
                <div v-for="band in bands" :key="band.label" class="flex items-center gap-3">
                  <span class="w-[132px] shrink-0 text-[10px] text-ink-500">{{ band.label }}</span>
                  <div class="h-1.5 flex-1 overflow-hidden rounded-pill bg-inset">
                    <div class="h-full rounded-pill bg-teal-500/75 transition-all duration-500" :style="{ width: `${band.value}%` }" />
                  </div>
                  <span class="tnum w-8 shrink-0 text-right text-[10px] text-ink-500">{{ band.value }}%</span>
                </div>
              </div>
            </div>
          </div>

          <EmptyState
            v-else
            title="已隐藏示例波形"
            description="未接入真实音频采集设备时，系统不会展示任何伪造的在线波形。"
            compact
          >
            <template #icon><AudioLines class="h-4.5 w-4.5" /></template>
            <template #action>
              <AppButton size="sm" @click="showDemoWave = true">重新查看示例</AppButton>
            </template>
          </EmptyState>
        </PanelCard>

        <!-- 事件列表 -->
        <PanelCard title="音频事件列表" :padded="false">
          <template #actions>
            <div class="w-[124px]">
              <AppSelect v-model="typeFilter" :options="typeOptions" size="sm" aria-label="事件类型" />
            </div>
            <div class="w-[150px]">
              <AppSelect v-model="linkedFilter" :options="linkedOptions" size="sm" aria-label="关联状态" />
            </div>
          </template>

          <div class="px-1">
            <DataTable :columns="columns" :rows="events" :loading="loading" dense clickable @row-click="(row) => { activeEvent = row; detailOpen = true }">
              <template #cell-occurredAt="{ row }">
                <span class="tnum text-xs text-ink-700">{{ formatTime(row.occurredAt, true) }}</span>
              </template>
              <template #cell-type="{ row }">
                <span class="inline-flex items-center gap-1.5">
                  <AudioLines class="h-3 w-3 text-teal-600" />
                  <span class="text-[13px] text-ink-800">{{ audioTypeLabel[row.type] }}</span>
                </span>
              </template>
              <template #cell-confidence="{ row }">
                <div class="flex items-center gap-2">
                  <div class="h-1 w-12 overflow-hidden rounded-pill bg-inset">
                    <div class="h-full rounded-pill bg-teal-500" :style="{ width: `${row.confidence * 100}%` }" />
                  </div>
                  <span class="tnum text-xs text-ink-600">{{ formatPercent(row.confidence * 100) }}</span>
                </div>
              </template>
              <template #cell-linked="{ row }">
                <span v-if="row.linkedRecognitionId" class="inline-flex items-center gap-1 font-mono text-[11px] text-brand-700">
                  <Link2 class="h-3 w-3" />{{ row.linkedRecognitionId }}
                </span>
                <span v-else class="text-xs text-ink-300">未关联</span>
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
                  @click.stop="activeEvent = row; detailOpen = true"
                >
                  详情
                </button>
              </template>
            </DataTable>
          </div>
          <div class="px-4 pt-2">
            <Pagination v-model:page="page" :total="total" :page-size="pageSize" label="条事件" />
          </div>
        </PanelCard>
      </div>

      <!-- 右侧 -->
      <aside class="flex flex-col gap-4">
        <PanelCard title="声音事件类别">
          <ul class="flex flex-col gap-1.5">
            <li
              v-for="item in audioTaxonomy"
              :key="item.key"
              class="flex items-center justify-between rounded-sm border px-2.5 py-2"
              :class="item.state === 'confirmed' ? 'border-line bg-surface' : 'border-dashed border-line-strong/70 bg-surface-muted/40'"
            >
              <div class="flex items-center gap-2">
                <span
                  class="h-1.5 w-1.5 rounded-full"
                  :class="item.state === 'confirmed' ? 'bg-teal-500' : 'bg-idle-500'"
                />
                <span class="text-xs" :class="item.state === 'confirmed' ? 'font-medium text-ink-800' : 'text-ink-400'">
                  {{ item.name }}
                </span>
              </div>
              <AppTag :tone="item.state === 'confirmed' ? 'teal' : 'neutral'">
                {{ item.state === 'confirmed' ? '已明确' : '待确认' }}
              </AppTag>
            </li>
          </ul>
          <p class="mt-2.5 text-[11px] leading-5 text-ink-400">
            原始需求仅明确「呼叫」「水声」「碰撞声」三类，其余类别待业务方确认后启用。
          </p>
        </PanelCard>

        <PanelCard title="音视频关联">
          <div class="rounded-md border border-line bg-surface-muted/40 p-3">
            <div class="flex items-center gap-2">
              <span class="flex-1 rounded-xs border border-brand-100 bg-brand-50 px-2 py-1.5 text-center text-[11px] font-medium text-brand-700">
                视频识别事件
              </span>
              <Link2 class="h-3.5 w-3.5 text-ink-300" />
              <span class="flex-1 rounded-xs border border-teal-500/20 bg-teal-100/60 px-2 py-1.5 text-center text-[11px] font-medium text-teal-600">
                音频事件
              </span>
            </div>
            <p class="mt-3 text-[11px] leading-5 text-ink-500">
              当行为识别与音频事件在时间窗口内同时命中（如「协助饮水」+「水声」），系统会提升该事件的关联可信度，并在详情中标注关联关系。
            </p>
          </div>
          <div class="mt-3 flex items-center gap-1.5 rounded-sm bg-warn-100/50 px-2.5 py-2 text-[11px] leading-5 text-warn-600">
            <TriangleAlert class="h-3 w-3 shrink-0" />
            融合推理尚未接入
          </div>
        </PanelCard>
      </aside>
    </div>

    <!-- 事件详情 -->
    <AppModal v-model:open="detailOpen" title="音频事件详情" size="md">
      <div v-if="activeEvent" class="flex flex-col gap-4">
        <div class="flex items-center justify-between">
          <div class="flex items-center gap-2">
            <span class="flex h-8 w-8 items-center justify-center rounded-sm bg-teal-100/70 text-teal-600">
              <AudioLines class="h-4 w-4" />
            </span>
            <div>
              <p class="text-sm font-medium text-ink-900">{{ audioTypeLabel[activeEvent.type] }}</p>
              <p class="font-mono text-[11px] text-ink-400">{{ activeEvent.id }}</p>
            </div>
          </div>
        </div>

          <dl class="divide-y divide-line/70 rounded-md border border-line">
          <div class="flex justify-between px-3 py-2 text-xs">
            <dt class="text-ink-500">发生时间</dt>
            <dd class="tnum text-ink-800">{{ formatTime(activeEvent.occurredAt, true) }}</dd>
          </div>
          <div class="flex justify-between px-3 py-2 text-xs">
            <dt class="text-ink-500">识别置信度</dt>
            <dd class="tnum text-ink-800">{{ formatPercent(activeEvent.confidence * 100) }}</dd>
          </div>
          <div class="flex justify-between px-3 py-2 text-xs">
            <dt class="text-ink-500">采集通道</dt>
            <dd class="text-ink-500">未接入</dd>
          </div>
          <div class="flex justify-between px-3 py-2 text-xs">
            <dt class="text-ink-500">关联识别事件</dt>
            <dd class="font-mono text-[11px] text-brand-700">{{ linkedEvent ?? '未关联' }}</dd>
          </div>
        </dl>
      </div>
      <template #footer>
        <AppButton size="sm" @click="detailOpen = false">关闭</AppButton>
        <AppButton size="sm" variant="primary" :disabled="!linkedEvent" @click="detailOpen = false">
          查看关联识别
        </AppButton>
      </template>
    </AppModal>

    <!-- 接入音频设备 -->
    <AppModal
      v-model:open="inputModal"
      title="接入音频采集设备"
      description="填写实际采集设备信息。"
      size="md"
    >
      <div class="flex flex-col gap-3.5">
        <div>
          <label class="mb-1.5 block text-xs font-medium text-ink-600">设备名称</label>
          <AppInput placeholder="例如：东区起居厅 · 环境麦克风" />
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="mb-1.5 block text-xs font-medium text-ink-600">采样率</label>
            <AppSelect
              :options="[
                { label: '16 kHz', value: '16000' },
                { label: '44.1 kHz', value: '44100' },
                { label: '48 kHz', value: '48000' },
              ]"
              placeholder="请选择"
            />
          </div>
          <div>
            <label class="mb-1.5 block text-xs font-medium text-ink-600">通道数</label>
            <AppSelect
              :options="[
                { label: '单通道', value: '1' },
                { label: '双通道', value: '2' },
              ]"
              placeholder="请选择"
            />
          </div>
        </div>
      </div>
      <template #footer>
        <AppButton size="sm" @click="inputModal = false">取消</AppButton>
        <AppButton size="sm" variant="primary" @click="inputModal = false; ui.notify('设备保存暂未开放', { description: '音频采集接入将在 ai_engine 模块完成后开放。', tone: 'warn' })">
          保存配置
        </AppButton>
      </template>
    </AppModal>
  </div>
</template>
