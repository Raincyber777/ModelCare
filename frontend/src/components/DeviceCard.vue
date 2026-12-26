<script setup lang="ts">
import { computed } from 'vue'
import { Activity, Cpu, HardDrive, Info, Network, Timer, Zap } from 'lucide-vue-next'
import type { EdgeDevice } from '@/types'
import AppProgress from './ui/AppProgress.vue'
import StatusIndicator from './StatusIndicator.vue'
import AppTag from './ui/AppTag.vue'
import { formatRelative } from '@/utils/format'

const props = defineProps<{ device: EdgeDevice }>()

const statusMeta = computed(() => {
  if (props.device.status === 'online') return { tone: 'ok' as const, label: '在线运行' }
  if (props.device.status === 'provisioning') return { tone: 'info' as const, label: '接入配置中' }
  return { tone: 'danger' as const, label: '离线' }
})

const memoryTone = computed(() => {
  if (props.device.memoryPercent === null) return 'idle' as const
  if (props.device.memoryPercent >= 85) return 'danger' as const
  if (props.device.memoryPercent >= 70) return 'warn' as const
  return 'ok' as const
})
</script>

<template>
  <article class="panel flex flex-col gap-4 p-4">
    <header class="flex items-start justify-between gap-3">
      <div class="min-w-0">
        <h3 class="truncate text-md font-semibold text-ink-900">{{ props.device.name }}</h3>
        <p class="mt-1 flex items-center gap-2 text-xs text-ink-500">
          <span class="font-mono text-ink-400">{{ props.device.serial }}</span>
          <span class="text-ink-300">·</span>
          <span class="truncate">{{ props.device.location }}</span>
        </p>
      </div>
      <StatusIndicator :tone="statusMeta.tone" :label="statusMeta.label" variant="pill" />
    </header>

    <div class="flex flex-wrap items-center gap-1.5">
      <AppTag v-if="props.device.hardwareModel" mono>{{ props.device.hardwareModel }}</AppTag>
      <AppTag v-else tone="warn">
        <Info class="h-3 w-3" />
        硬件型号未配置
      </AppTag>
      <AppTag v-if="props.device.tops !== null" mono>{{ props.device.tops }} TOPS</AppTag>
      <AppTag v-else tone="neutral">算力未上报</AppTag>
      <AppTag :tone="props.device.accelerator ? 'brand' : 'neutral'">
        {{ props.device.accelerator ?? '加速卡未识别' }}
      </AppTag>
    </div>

    <div class="grid grid-cols-2 gap-4">
      <div>
        <div class="mb-1.5 flex items-center gap-1.5 text-xs text-ink-500">
          <Cpu class="h-3 w-3" /> CPU
          <span class="tnum ml-auto font-medium text-ink-800">
            {{ props.device.cpuPercent === null ? '—' : `${props.device.cpuPercent}%` }}
          </span>
        </div>
        <AppProgress :value="props.device.cpuPercent ?? 0" :tone="props.device.cpuPercent === null ? 'idle' : 'info'" />
      </div>
      <div>
        <div class="mb-1.5 flex items-center gap-1.5 text-xs text-ink-500">
          <HardDrive class="h-3 w-3" /> 内存
          <span class="tnum ml-auto font-medium text-ink-800">
            {{ props.device.memoryPercent === null ? '—' : `${props.device.memoryPercent}%` }}
          </span>
        </div>
        <AppProgress
          :value="props.device.memoryPercent ?? 0"
          :tone="memoryTone"
        />
      </div>
    </div>

    <div class="rounded-sm border border-line/70 bg-surface-muted/50 px-3 py-2.5">
      <div class="flex items-center justify-between text-xs">
        <span class="flex items-center gap-1.5 text-ink-500"><Zap class="h-3 w-3" /> GPU / NPU 占用</span>
        <span class="tnum text-ink-700">
          {{ props.device.acceleratorPercent === null ? '未接入加速卡数据' : `${props.device.acceleratorPercent}%` }}
        </span>
      </div>
      <div class="mt-2 flex items-center justify-between text-xs">
        <span class="flex items-center gap-1.5 text-ink-500"><Timer class="h-3 w-3" /> 推理延迟</span>
        <span class="tnum text-ink-700">
          {{ props.device.inferenceLatencyMs === null ? '—' : `${props.device.inferenceLatencyMs} ms` }}
        </span>
      </div>
      <div class="mt-2 flex items-center justify-between text-xs">
        <span class="flex items-center gap-1.5 text-ink-500"><Activity class="h-3 w-3" /> 最近心跳</span>
        <span class="tnum text-ink-700">
          {{ props.device.lastHeartbeatAt ? formatRelative(props.device.lastHeartbeatAt) : '未上报' }}
        </span>
      </div>
    </div>

    <footer class="flex items-center justify-between border-t border-line/70 pt-3 text-xs">
      <span class="flex items-center gap-1.5 text-ink-500">
        <Network class="h-3 w-3" />
        {{ props.device.network === 'wired' ? '有线网络' : props.device.network === 'wireless' ? '无线网络' : '网络未连接' }}
      </span>
      <span class="flex items-center gap-1.5">
        <StatusIndicator
          :tone="
            props.device.modelDeployState === 'deployed'
              ? 'ok'
              : props.device.modelDeployState === 'pending'
                ? 'warn'
                : 'idle'
          "
          :label="
            props.device.modelDeployState === 'deployed'
              ? `已部署 ${props.device.deployedModels} 个模型`
              : props.device.modelDeployState === 'pending'
                ? '等待模型部署'
                : '未部署模型'
          "
          size="sm"
        />
      </span>
    </footer>
  </article>
</template>
