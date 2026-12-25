<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { AudioLines, Check, Clock3, Cpu, FileText, MapPin, X } from 'lucide-vue-next'
import type { AudioEvent, RecognitionEvent } from '@/types'
import DetailDrawer from './DetailDrawer.vue'
import StatusIndicator from './StatusIndicator.vue'
import DemoBadge from './DemoBadge.vue'
import AppButton from './ui/AppButton.vue'
import AppTag from './ui/AppTag.vue'
import { formatDateTime, formatDuration, formatTime } from '@/utils/format'
import { audioTypeLabel, recognitionStatusMeta } from '@/utils/status'
import { categoryPalette } from '@/utils/category'
import { api } from '@/api'
import { useUiStore } from '@/stores/ui'

const open = defineModel<boolean>('open', { default: false })

const props = defineProps<{
  event: RecognitionEvent | null
  audioEvents?: AudioEvent[]
}>()

const emit = defineEmits<{ reviewed: [event: RecognitionEvent] }>()

const ui = useUiStore()
const saving = ref<'confirm' | 'dismiss' | null>(null)
const fetchedAudio = ref<AudioEvent[]>([])

watch(open, (value) => {
  if (value) saving.value = null
})

watch(
  () => [open.value, props.event?.id],
  async () => {
    if (!open.value || !props.event) return
    if (props.audioEvents?.length) return
    const result = await api.listAudioEvents({ pageSize: 200 })
    fetchedAudio.value = result.items
  },
)

const statusMeta = computed(() =>
  props.event ? recognitionStatusMeta[props.event.status] : recognitionStatusMeta.processing,
)
const palette = computed(() => categoryPalette(props.event?.categoryCode ?? ''))

const linkedAudio = computed(() => {
  if (!props.event) return []
  const pool = props.audioEvents?.length ? props.audioEvents : fetchedAudio.value
  return pool.filter((a) => props.event!.audioEventIds.includes(a.id))
})

const confidenceTone = computed(() => {
  const value = props.event?.confidence ?? 0
  if (value >= 0.9) return 'text-ok-600'
  if (value >= 0.8) return 'text-teal-600'
  if (value >= 0.7) return 'text-warn-600'
  return 'text-danger-600'
})

async function review(action: 'confirm' | 'dismiss') {
  if (!props.event) return
  saving.value = action
  try {
    const updated = await api.reviewEvent(props.event.id, action)
    emit('reviewed', updated)
    ui.notify(action === 'confirm' ? '已确认该识别结果' : '已标记为误报', {
      description: '演示模式：复核状态保存在前端 Mock 数据层，不会写入真实业务库。',
      tone: action === 'confirm' ? 'ok' : 'warn',
    })
    open.value = false
  } catch (e) {
    ui.notify('复核失败', {
      description: e instanceof Error ? e.message : '请稍后重试',
      tone: 'danger',
    })
  } finally {
    saving.value = null
  }
}
</script>

<template>
  <DetailDrawer
    v-model:open="open"
    :title="props.event?.categoryName ?? '识别详情'"
    :subtitle="props.event ? `事件编号 ${props.event.id}` : undefined"
    width="md"
  >
    <template v-if="props.event">
      <div class="flex items-center justify-between">
        <StatusIndicator :tone="statusMeta.tone" :label="statusMeta.label" variant="pill" />
        <DemoBadge />
      </div>

      <!-- 置信度概览 -->
      <div class="rounded-md border border-line bg-surface-muted/40 p-4">
        <div class="flex items-end justify-between">
          <div>
            <p class="text-xs text-ink-500">识别置信度</p>
            <p class="tnum mt-1 text-[34px] font-semibold leading-none tracking-tight" :class="confidenceTone">
              {{ ((props.event.confidence ?? 0) * 100).toFixed(0) }}<span class="text-md">%</span>
            </p>
          </div>
          <div class="text-right">
            <p class="text-xs text-ink-500">持续时长</p>
            <p class="tnum mt-1 text-md font-medium text-ink-900">{{ formatDuration(props.event.durationSec) }}</p>
          </div>
        </div>
        <div class="mt-3 h-1.5 w-full overflow-hidden rounded-pill bg-inset">
          <div
            class="h-full rounded-pill transition-all duration-700"
            :class="
              props.event.confidence >= 0.9
                ? 'bg-ok-500'
                : props.event.confidence >= 0.8
                  ? 'bg-teal-500'
                  : props.event.confidence >= 0.7
                    ? 'bg-warn-500'
                    : 'bg-danger-500'
            "
            :style="{ width: `${props.event.confidence * 100}%` }"
          />
        </div>
        <p class="mt-2 text-[11px] text-ink-400">
          置信度低于 0.80 时进入人工复核队列（阈值可在系统设置中调整）
        </p>
      </div>

      <!-- 识别时间轴 -->
      <section>
        <h4 class="mb-2.5 flex items-center gap-1.5 text-xs font-medium text-ink-700">
          <Clock3 class="h-3.5 w-3.5 text-ink-400" /> 识别时间轴
        </h4>
        <div class="rounded-md border border-line px-4 py-3">
          <div class="flex items-center justify-between text-xs">
            <div>
              <p class="text-[11px] text-ink-400">开始</p>
              <p class="tnum mt-0.5 font-medium text-ink-800">{{ formatDateTime(props.event.startedAt) }}</p>
            </div>
            <div class="text-right">
              <p class="text-[11px] text-ink-400">结束</p>
              <p class="tnum mt-0.5 font-medium text-ink-800">
                {{ props.event.endedAt ? formatDateTime(props.event.endedAt) : '识别进行中' }}
              </p>
            </div>
          </div>
          <div class="mt-3 flex items-center gap-2">
            <span class="h-2 w-2 rounded-full bg-brand-600" />
            <div class="relative h-1 flex-1 rounded-pill bg-inset">
              <div class="absolute inset-y-0 left-0 w-full rounded-pill bg-brand-600/40" />
            </div>
            <span class="h-2 w-2 rounded-full bg-teal-500" />
          </div>
          <p class="mt-2 text-[11px] text-ink-400">
            时间轴长度按事件持续时长等比映射，同一视频源内的其它事件未在此时段出现。
          </p>
        </div>
      </section>

      <!-- 基础信息 -->
      <section>
        <h4 class="mb-2.5 flex items-center gap-1.5 text-xs font-medium text-ink-700">
          <FileText class="h-3.5 w-3.5 text-ink-400" /> 识别信息
        </h4>
        <dl class="divide-y divide-line/70 rounded-md border border-line">
          <div class="flex items-center justify-between px-3 py-2.5 text-xs">
            <dt class="text-ink-500">行为类别</dt>
            <dd class="flex items-center gap-1.5">
              <span class="h-2 w-2 rounded-full" :class="palette.bar" />
              <span class="font-medium text-ink-800">{{ props.event.categoryName }}</span>
              <AppTag mono>{{ props.event.categoryCode }}</AppTag>
            </dd>
          </div>
          <div class="flex items-center justify-between px-3 py-2.5 text-xs">
            <dt class="flex items-center gap-1.5 text-ink-500"><MapPin class="h-3 w-3" /> 视频来源</dt>
            <dd class="text-right">
              <span class="font-medium text-ink-800">{{ props.event.sourceName }}</span>
              <p class="mt-0.5 text-[11px] text-ink-400">{{ props.event.area }}</p>
            </dd>
          </div>
          <div class="flex items-center justify-between px-3 py-2.5 text-xs">
            <dt class="flex items-center gap-1.5 text-ink-500"><Cpu class="h-3 w-3" /> 模型版本</dt>
            <dd class="font-mono text-[11px] text-ink-700">{{ props.event.modelVersion }}</dd>
          </div>
        </dl>
      </section>

      <!-- 音频关联 -->
      <section>
        <h4 class="mb-2.5 flex items-center gap-1.5 text-xs font-medium text-ink-700">
          <AudioLines class="h-3.5 w-3.5 text-ink-400" /> 关联音频事件
        </h4>
        <div v-if="linkedAudio.length" class="flex flex-col gap-2">
          <div
            v-for="audio in linkedAudio"
            :key="audio.id"
            class="flex items-center justify-between rounded-md border border-teal-500/20 bg-teal-100/40 px-3 py-2.5"
          >
            <div>
              <p class="text-xs font-medium text-ink-800">{{ audioTypeLabel[audio.type] }}</p>
              <p class="tnum mt-0.5 text-[11px] text-ink-400">
                {{ formatTime(audio.occurredAt, true) }} · {{ audio.id }}
              </p>
            </div>
            <span class="tnum text-xs text-teal-600">{{ (audio.confidence * 100).toFixed(0) }}%</span>
          </div>
        </div>
        <p
          v-else
          class="rounded-md border border-dashed border-line-strong/70 px-3 py-3 text-[11px] leading-5 text-ink-400"
        >
          该识别结果未关联音频事件。音频采集设备尚未接入，音视频融合判断暂不可用。
        </p>
      </section>

      <p class="rounded-sm bg-surface-muted/70 px-3 py-2 text-[11px] leading-5 text-ink-400">
        本页展示的是演示数据，非真实 AI 推理结果。复核操作仅更新前端演示状态。
      </p>
    </template>

    <template #footer>
      <div class="flex items-center justify-between gap-2">
        <span class="text-[11px] text-ink-400">复核结果将标记事件状态</span>
        <div class="flex gap-2">
          <AppButton size="sm" :loading="saving === 'dismiss'" @click="review('dismiss')">
            <template #icon><X class="h-3.5 w-3.5" /></template>
            标记误报
          </AppButton>
          <AppButton size="sm" variant="primary" :loading="saving === 'confirm'" @click="review('confirm')">
            <template #icon><Check class="h-3.5 w-3.5" /></template>
            确认有效
          </AppButton>
        </div>
      </div>
    </template>
  </DetailDrawer>
</template>
