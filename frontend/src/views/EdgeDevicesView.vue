<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { Cpu, Info, MemoryStick, Plus, RefreshCw, ServerCog, ShieldAlert, Wifi } from 'lucide-vue-next'
import { api } from '@/api'
import type { EdgeDevice } from '@/types'
import PageHeader from '@/components/PageHeader.vue'
import PanelCard from '@/components/PanelCard.vue'
import DeviceCard from '@/components/DeviceCard.vue'
import DemoBadge from '@/components/DemoBadge.vue'
import LoadingState from '@/components/LoadingState.vue'
import AppButton from '@/components/ui/AppButton.vue'
import AppInput from '@/components/ui/AppInput.vue'
import AppModal from '@/components/ui/AppModal.vue'
import AppTag from '@/components/ui/AppTag.vue'
import { useUiStore } from '@/stores/ui'

const ui = useUiStore()
const devices = ref<EdgeDevice[]>([])
const loading = ref(true)
const modalOpen = ref(false)

const summary = computed(() => {
  const online = devices.value.filter((d) => d.status === 'online').length
  const configured = devices.value.filter((d) => d.hardwareModel).length
  const latency = devices.value.find((d) => d.inferenceLatencyMs !== null)?.inferenceLatencyMs ?? null
  return { online, configured, latency }
})

async function load() {
  loading.value = true
  try {
    devices.value = await api.listEdgeDevices()
  } finally {
    loading.value = false
  }
}

onMounted(load)

function submit() {
  modalOpen.value = false
  ui.notify('演示环境未注册真实节点', {
    description: '边缘节点注册需要设备端上报硬件指纹与算力信息，当前版本仅保留接入流程。',
    tone: 'warn',
  })
}
</script>

<template>
  <div class="mx-auto max-w-[1600px]">
    <PageHeader
      eyebrow="Edge Nodes"
      title="边缘设备管理"
      description="边缘计算节点的运行状态、资源占用与模型部署情况。硬件型号与算力必须来自实际配置，系统不做默认假设。"
    >
      <template #actions>
        <DemoBadge text="演示节点" />
        <AppButton size="sm" @click="load">
          <template #icon><RefreshCw class="h-3.5 w-3.5" /></template>
          刷新状态
        </AppButton>
        <AppButton size="sm" variant="primary" @click="modalOpen = true">
          <template #icon><Plus class="h-3.5 w-3.5" /></template>
          接入边缘节点
        </AppButton>
      </template>
    </PageHeader>

    <LoadingState v-if="loading" class="mt-8" :rows="4" label="正在载入边缘节点状态" />

    <template v-else>
      <!-- 概览条 -->
      <div class="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <div class="rounded-md border border-line bg-surface px-4 py-3">
          <p class="text-[11px] text-ink-500">节点总数</p>
          <p class="mt-1 flex items-baseline gap-1.5">
            <span class="tnum text-xl font-semibold text-ink-900">{{ devices.length }}</span>
            <span class="text-[11px] text-ink-400">台</span>
          </p>
        </div>
        <div class="rounded-md border border-line bg-surface px-4 py-3">
          <p class="text-[11px] text-ink-500">在线节点</p>
          <p class="mt-1 flex items-baseline gap-1.5">
            <span class="tnum text-xl font-semibold text-ok-600">{{ summary.online }}</span>
            <span class="text-[11px] text-ink-400">台</span>
          </p>
        </div>
        <div class="rounded-md border border-line bg-surface px-4 py-3">
          <p class="text-[11px] text-ink-500">已填写硬件信息</p>
          <p class="mt-1 flex items-baseline gap-1.5">
            <span class="tnum text-xl font-semibold text-warn-600">{{ summary.configured }}</span>
            <span class="text-[11px] text-ink-400">台</span>
          </p>
        </div>
        <div class="rounded-md border border-line bg-surface px-4 py-3">
          <p class="text-[11px] text-ink-500">当前推理延迟</p>
          <p class="mt-1 flex items-baseline gap-1.5">
            <span class="tnum text-xl font-semibold text-ink-900">
              {{ summary.latency ?? '—' }}
            </span>
            <span class="text-[11px] text-ink-400">{{ summary.latency ? 'ms（演示值）' : '未上报' }}</span>
          </p>
        </div>
      </div>

      <!-- 节点卡片 -->
      <div class="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
        <DeviceCard v-for="device in devices" :key="device.id" :device="device" />
      </div>

      <div class="mt-4 grid grid-cols-1 gap-4 xl:grid-cols-3">
        <PanelCard
          class="xl:col-span-2"
          title="硬件与算力配置"
          subtitle="以下字段需由设备端上报或由管理员填写，系统不会预填"
        >
          <template #actions>
            <AppTag tone="warn"><ShieldAlert class="h-3 w-3" />尚未配置</AppTag>
          </template>
          <ul class="divide-y divide-line/70">
            <li class="flex items-start gap-3 py-2.5">
              <span class="mt-0.5 flex h-6 w-6 items-center justify-center rounded-xs bg-surface-muted text-ink-400">
                <ServerCog class="h-3.5 w-3.5" />
              </span>
              <div class="min-w-0 flex-1">
                <p class="text-xs font-medium text-ink-800">硬件型号</p>
                <p class="mt-0.5 text-[11px] leading-5 text-ink-500">
                  需填写实际边缘盒子 / 工控机型号（如设备铭牌信息），用于性能基线与兼容性判断。
                </p>
              </div>
              <span class="shrink-0 text-[11px] text-ink-300">未填写</span>
            </li>
            <li class="flex items-start gap-3 py-2.5">
              <span class="mt-0.5 flex h-6 w-6 items-center justify-center rounded-xs bg-surface-muted text-ink-400">
                <Cpu class="h-3.5 w-3.5" />
              </span>
              <div class="min-w-0 flex-1">
                <p class="text-xs font-medium text-ink-800">AI 算力（TOPS）</p>
                <p class="mt-0.5 text-[11px] leading-5 text-ink-500">
                  仅在设备实际具备加速能力时由设备上报，禁止按型号猜测；未上报时相关图表保持空值。
                </p>
              </div>
              <span class="shrink-0 text-[11px] text-ink-300">未上报</span>
            </li>
            <li class="flex items-start gap-3 py-2.5">
              <span class="mt-0.5 flex h-6 w-6 items-center justify-center rounded-xs bg-surface-muted text-ink-400">
                <MemoryStick class="h-3.5 w-3.5" />
              </span>
              <div class="min-w-0 flex-1">
                <p class="text-xs font-medium text-ink-800">加速卡 / NPU 类型</p>
                <p class="mt-0.5 text-[11px] leading-5 text-ink-500">
                  模型运行时需与加速卡类型匹配；未识别时模型加载按钮保持不可用。
                </p>
              </div>
              <span class="shrink-0 text-[11px] text-ink-300">未识别</span>
            </li>
            <li class="flex items-start gap-3 py-2.5">
              <span class="mt-0.5 flex h-6 w-6 items-center justify-center rounded-xs bg-surface-muted text-ink-400">
                <Wifi class="h-3.5 w-3.5" />
              </span>
              <div class="min-w-0 flex-1">
                <p class="text-xs font-medium text-ink-800">网络与时钟同步</p>
                <p class="mt-0.5 text-[11px] leading-5 text-ink-500">
                  节点需与院区 NTP 对齐时间，否则音视频事件的时间关联将出现偏差。
                </p>
              </div>
              <span class="shrink-0 text-[11px] text-ink-300">待校验</span>
            </li>
          </ul>
        </PanelCard>

        <PanelCard title="接入说明" subtitle="当前版本仅保留流程">
          <div class="flex flex-col gap-3">
            <div class="rounded-sm border border-line bg-surface-muted/40 p-3">
              <p class="text-[11px] font-medium text-ink-700">1 · 设备注册</p>
              <p class="mt-1 text-[11px] leading-5 text-ink-500">
                在节点侧运行接入脚本，上报序列号、硬件型号与可用加速能力。
              </p>
            </div>
            <div class="rounded-sm border border-line bg-surface-muted/40 p-3">
              <p class="text-[11px] font-medium text-ink-700">2 · 模型下发</p>
              <p class="mt-1 text-[11px] leading-5 text-ink-500">
                在「模型管理」中选择已校验的模型版本并下发至该节点。
              </p>
            </div>
            <div class="rounded-sm border border-line bg-surface-muted/40 p-3">
              <p class="text-[11px] font-medium text-ink-700">3 · 状态回传</p>
              <p class="mt-1 text-[11px] leading-5 text-ink-500">
                节点按固定周期回传 CPU / 内存 / 加速卡占用与推理延迟。
              </p>
            </div>
            <p class="flex items-start gap-1.5 rounded-sm bg-warn-100/50 px-2.5 py-2 text-[11px] leading-5 text-warn-600">
              <Info class="mt-0.5 h-3 w-3 shrink-0" />
              演示版本不会真正注册设备，也不会伪造算力与延迟数据。
            </p>
          </div>
        </PanelCard>
      </div>
    </template>

    <AppModal
      v-model:open="modalOpen"
      title="接入边缘节点"
      description="登记节点基本信息。硬件型号与算力仍需由设备端上报后校验。"
      size="md"
    >
      <div class="flex flex-col gap-3.5">
        <div>
          <label class="mb-1.5 block text-xs font-medium text-ink-600">节点名称</label>
          <AppInput placeholder="例如：边缘节点 · 南区护理站" />
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="mb-1.5 block text-xs font-medium text-ink-600">设备编号</label>
            <AppInput placeholder="CARE-EA-00XX" />
          </div>
          <div>
            <label class="mb-1.5 block text-xs font-medium text-ink-600">硬件型号</label>
            <AppInput placeholder="留空表示由设备上报" />
          </div>
        </div>
        <p class="rounded-sm bg-surface-muted/70 px-2.5 py-2 text-[11px] leading-5 text-ink-500">
          未填写的字段将保持「未配置」状态，不会使用任何默认值推断算力或性能。
        </p>
      </div>
      <template #footer>
        <AppButton size="sm" @click="modalOpen = false">取消</AppButton>
        <AppButton size="sm" variant="primary" @click="submit">提交登记</AppButton>
      </template>
    </AppModal>
  </div>
</template>
