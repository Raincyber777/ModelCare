<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import {
  AudioLines,
  Boxes,
  CheckCircle2,
  FileWarning,
  Info,
  RefreshCw,
  ScanFace,
  UploadCloud,
} from 'lucide-vue-next'
import { api } from '@/api'
import type { ModelItem } from '@/types'
import PageHeader from '@/components/PageHeader.vue'
import PanelCard from '@/components/PanelCard.vue'
import StatusIndicator from '@/components/StatusIndicator.vue'
import DemoBadge from '@/components/DemoBadge.vue'
import LoadingState from '@/components/LoadingState.vue'
import AppButton from '@/components/ui/AppButton.vue'
import AppModal from '@/components/ui/AppModal.vue'
import AppSwitch from '@/components/ui/AppSwitch.vue'
import AppTag from '@/components/ui/AppTag.vue'
import { loadStateMeta } from '@/utils/status'
import { formatRelative } from '@/utils/format'
import { useUiStore } from '@/stores/ui'

const ui = useUiStore()
const models = ref<ModelItem[]>([])
const loading = ref(true)
const busyId = ref<string | null>(null)
const togglingId = ref<string | null>(null)
const infoOpen = ref(false)
const activeModel = ref<ModelItem | null>(null)
const importOpen = ref(false)

const videoModels = computed(() => models.value.filter((m) => m.kind === 'video'))
const audioModels = computed(() => models.value.filter((m) => m.kind === 'audio'))
const loadedCount = computed(() => models.value.filter((m) => m.loadState === 'loaded').length)

async function load() {
  loading.value = true
  try {
    models.value = await api.listModels()
  } finally {
    loading.value = false
  }
}

onMounted(load)

async function setLoad(model: ModelItem, action: 'load' | 'unload') {
  busyId.value = model.id
  try {
    const updated = await api.setModelLoadState(model.id, action)
    models.value = models.value.map((m) => (m.id === updated.id ? updated : m))
    if (updated.loadState === 'failed') {
      ui.notify('模型加载失败', {
        description: '模型文件校验未通过（文件缺失）。请重新上传后再加载。',
        tone: 'danger',
      })
    } else {
      ui.notify(action === 'load' ? '模型已加载' : '模型已卸载', {
        description: '演示模式：加载状态保存在前端 Mock 数据层，未在真实设备上执行。',
        tone: 'ok',
      })
    }
  } finally {
    busyId.value = null
  }
}

async function toggleEnabled(model: ModelItem) {
  togglingId.value = model.id
  try {
    const updated = await api.toggleModel(model.id, !model.enabled)
    models.value = models.value.map((m) => (m.id === updated.id ? updated : m))
    ui.notify(updated.enabled ? '模型已启用' : '模型已停用', {
      description: model.name,
      tone: updated.enabled ? 'ok' : 'warn',
    })
  } finally {
    togglingId.value = null
  }
}

function openInfo(model: ModelItem) {
  activeModel.value = model
  infoOpen.value = true
}
</script>

<template>
  <div class="mx-auto max-w-[1600px]">
    <PageHeader
      eyebrow="Model Registry"
      title="模型管理"
      description="视频与音频识别模型的登记、文件校验与加载状态。当前版本不执行真实推理与训练。"
    >
      <template #actions>
        <DemoBadge text="演示模型记录" />
        <AppButton size="sm" @click="load">
          <template #icon><RefreshCw class="h-3.5 w-3.5" /></template>
          刷新
        </AppButton>
        <AppButton size="sm" variant="primary" @click="importOpen = true">
          <template #icon><UploadCloud class="h-3.5 w-3.5" /></template>
          导入模型
        </AppButton>
      </template>
    </PageHeader>

    <LoadingState v-if="loading" class="mt-8" :rows="4" label="正在载入模型清单" />

    <template v-else>
      <div class="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-3">
        <div class="rounded-md border border-line bg-surface px-4 py-3">
          <p class="text-[11px] text-ink-500">已登记模型</p>
          <p class="tnum mt-1 text-xl font-semibold text-ink-900">{{ models.length }}<span class="ml-1 text-[11px] font-normal text-ink-400">个</span></p>
        </div>
        <div class="rounded-md border border-line bg-surface px-4 py-3">
          <p class="text-[11px] text-ink-500">已加载运行</p>
          <p class="tnum mt-1 text-xl font-semibold text-ok-600">{{ loadedCount }}<span class="ml-1 text-[11px] font-normal text-ink-400">个</span></p>
        </div>
        <div class="rounded-md border border-line bg-surface px-4 py-3">
          <p class="text-[11px] text-ink-500">推理设备绑定</p>
          <p class="mt-1 flex items-baseline gap-1.5">
            <span class="text-md font-semibold text-warn-600">未绑定</span>
            <span class="text-[11px] text-ink-400">边缘节点未上报加速卡</span>
          </p>
        </div>
      </div>

      <div class="mt-4 flex flex-col gap-4">
        <PanelCard
          :title="`视频识别模型 · ${videoModels.length}`"
          subtitle="用于照护行为、体位与区域存在性等视觉任务"
          :padded="false"
        >
          <template #actions>
            <AppTag tone="brand"><ScanFace class="h-3 w-3" />Vision</AppTag>
          </template>
          <ul class="divide-y divide-line/70">
            <li
              v-for="model in videoModels"
              :key="model.id"
              class="group flex flex-wrap items-center gap-x-6 gap-y-3 px-4 py-3.5 transition-colors hover:bg-brand-50/30"
            >
              <div class="flex min-w-[240px] flex-1 items-start gap-3">
                <span
                  class="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-sm border"
                  :class="
                    model.loadState === 'loaded'
                      ? 'border-teal-500/25 bg-teal-100/60 text-teal-600'
                      : model.fileState === 'missing'
                        ? 'border-danger-500/25 bg-danger-100/60 text-danger-600'
                        : 'border-line bg-surface-muted text-ink-400'
                  "
                >
                  <ScanFace class="h-4 w-4" />
                </span>
                <div class="min-w-0">
                  <div class="flex flex-wrap items-center gap-1.5">
                    <p class="text-[13px] font-medium text-ink-900">{{ model.name }}</p>
                    <AppTag mono>{{ model.version }}</AppTag>
                    <DemoBadge v-if="model.origin === 'demo'" :icon="false" />
                  </div>
                  <p class="mt-1 text-[11px] leading-5 text-ink-500">{{ model.description }}</p>
                </div>
              </div>

              <dl class="flex shrink-0 gap-6 text-[11px]">
                <div>
                  <dt class="text-ink-400">格式</dt>
                  <dd class="mt-0.5 font-mono text-ink-700">{{ model.format }}</dd>
                </div>
                <div>
                  <dt class="text-ink-400">大小</dt>
                  <dd class="tnum mt-0.5 text-ink-700">{{ model.sizeMb ? `${model.sizeMb} MB` : '—' }}</dd>
                </div>
                <div>
                  <dt class="text-ink-400">更新</dt>
                  <dd class="mt-0.5 text-ink-700">{{ formatRelative(model.updatedAt) }}</dd>
                </div>
                <div>
                  <dt class="text-ink-400">推理设备</dt>
                  <dd class="mt-0.5 text-warn-600">{{ model.runtime ?? '未绑定' }}</dd>
                </div>
              </dl>

              <div class="flex shrink-0 items-center gap-3">
                <StatusIndicator
                  :tone="loadStateMeta[model.loadState].tone"
                  :label="loadStateMeta[model.loadState].label"
                  variant="pill"
                />
                <div class="flex items-center gap-1.5">
                  <span class="text-[10px] text-ink-400">启用</span>
                  <AppSwitch
                    :model-value="model.enabled"
                    :disabled="togglingId === model.id"
                    :label="`启用 ${model.name}`"
                    @update:model-value="toggleEnabled(model)"
                  />
                </div>
              </div>

              <div class="ml-auto flex shrink-0 items-center gap-1">
                <AppButton
                  v-if="model.loadState !== 'loaded'"
                  size="sm"
                  :loading="busyId === model.id"
                  :disabled="model.fileState === 'missing'"
                  @click="setLoad(model, 'load')"
                >
                  <template #icon><CheckCircle2 class="h-3.5 w-3.5" /></template>
                  加载
                </AppButton>
                <AppButton v-else size="sm" :loading="busyId === model.id" @click="setLoad(model, 'unload')">
                  卸载
                </AppButton>
                <button
                  class="rounded-xs p-1.5 text-ink-400 transition-colors hover:bg-inset hover:text-ink-900"
                  title="模型信息"
                  @click="openInfo(model)"
                >
                  <Info class="h-3.5 w-3.5" />
                </button>
              </div>
            </li>
          </ul>
        </PanelCard>

        <PanelCard
          :title="`音频识别模型 · ${audioModels.length}`"
          subtitle="用于环境声音事件与语音关键词识别"
          :padded="false"
        >
          <template #actions>
            <AppTag tone="teal"><AudioLines class="h-3 w-3" />Audio</AppTag>
          </template>
          <ul class="divide-y divide-line/70">
            <li
              v-for="model in audioModels"
              :key="model.id"
              class="group flex flex-wrap items-center gap-x-6 gap-y-3 px-4 py-3.5 transition-colors hover:bg-teal-100/20"
            >
              <div class="flex min-w-[240px] flex-1 items-start gap-3">
                <span
                  class="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-sm border"
                  :class="
                    model.loadState === 'loaded'
                      ? 'border-teal-500/25 bg-teal-100/60 text-teal-600'
                      : 'border-line bg-surface-muted text-ink-400'
                  "
                >
                  <AudioLines class="h-4 w-4" />
                </span>
                <div class="min-w-0">
                  <div class="flex flex-wrap items-center gap-1.5">
                    <p class="text-[13px] font-medium text-ink-900">{{ model.name }}</p>
                    <AppTag mono>{{ model.version }}</AppTag>
                    <DemoBadge v-if="model.origin === 'demo'" :icon="false" />
                  </div>
                  <p class="mt-1 text-[11px] leading-5 text-ink-500">{{ model.description }}</p>
                </div>
              </div>

              <dl class="flex shrink-0 gap-6 text-[11px]">
                <div>
                  <dt class="text-ink-400">格式</dt>
                  <dd class="mt-0.5 font-mono text-ink-700">{{ model.format }}</dd>
                </div>
                <div>
                  <dt class="text-ink-400">大小</dt>
                  <dd class="tnum mt-0.5 text-ink-700">{{ model.sizeMb ? `${model.sizeMb} MB` : '—' }}</dd>
                </div>
                <div>
                  <dt class="text-ink-400">更新</dt>
                  <dd class="mt-0.5 text-ink-700">{{ formatRelative(model.updatedAt) }}</dd>
                </div>
                <div>
                  <dt class="text-ink-400">推理设备</dt>
                  <dd class="mt-0.5 text-warn-600">{{ model.runtime ?? '未绑定' }}</dd>
                </div>
              </dl>

              <div class="flex shrink-0 items-center gap-3">
                <StatusIndicator
                  :tone="loadStateMeta[model.loadState].tone"
                  :label="loadStateMeta[model.loadState].label"
                  variant="pill"
                />
                <div class="flex items-center gap-1.5">
                  <span class="text-[10px] text-ink-400">启用</span>
                  <AppSwitch
                    :model-value="model.enabled"
                    :disabled="togglingId === model.id"
                    :label="`启用 ${model.name}`"
                    @update:model-value="toggleEnabled(model)"
                  />
                </div>
              </div>

              <div class="ml-auto flex shrink-0 items-center gap-1">
                <AppButton
                  v-if="model.loadState !== 'loaded'"
                  size="sm"
                  :loading="busyId === model.id"
                  @click="setLoad(model, 'load')"
                >
                  加载
                </AppButton>
                <AppButton v-else size="sm" :loading="busyId === model.id" @click="setLoad(model, 'unload')">
                  卸载
                </AppButton>
                <button
                  class="rounded-xs p-1.5 text-ink-400 transition-colors hover:bg-inset hover:text-ink-900"
                  title="模型信息"
                  @click="openInfo(model)"
                >
                  <Info class="h-3.5 w-3.5" />
                </button>
              </div>
            </li>
          </ul>
        </PanelCard>
      </div>

      <div class="mt-4 grid grid-cols-1 gap-4 xl:grid-cols-3">
        <PanelCard class="xl:col-span-2" title="模型文件与部署说明">
          <div class="flex flex-col gap-2.5 text-[11px] leading-6 text-ink-500">
            <p class="flex items-start gap-2">
              <Boxes class="mt-0.5 h-3.5 w-3.5 shrink-0 text-ink-400" />
              模型文件应放置在仓库根目录的 <code class="rounded-xs bg-surface-muted px-1 font-mono text-[10px] text-ink-700">models/</code>
              目录中，按「类型-名称-版本」命名；本版本不包含真实权重文件。
            </p>
            <p class="flex items-start gap-2">
              <CheckCircle2 class="mt-0.5 h-3.5 w-3.5 shrink-0 text-ok-500" />
              加载/卸载操作由边缘节点执行，前后端仅维护状态与下发指令；Django 视图层不执行推理。
            </p>
            <p class="flex items-start gap-2">
              <FileWarning class="mt-0.5 h-3.5 w-3.5 shrink-0 text-warn-500" />
              「区域人员存在性检测」为演示异常态：模型文件缺失，加载会失败，用于验证错误处理流程。
            </p>
          </div>
        </PanelCard>

        <PanelCard title="推理运行时" subtitle="等待边缘节点接入">
          <dl class="divide-y divide-line/70">
            <div class="flex justify-between py-2 text-xs">
              <dt class="text-ink-500">运行时</dt>
              <dd class="text-ink-300">未接入</dd>
            </div>
            <div class="flex justify-between py-2 text-xs">
              <dt class="text-ink-500">ONNX Runtime</dt>
              <dd class="text-ink-300">未检测</dd>
            </div>
            <div class="flex justify-between py-2 text-xs">
              <dt class="text-ink-500">PyTorch</dt>
              <dd class="text-ink-300">未检测</dd>
            </div>
            <div class="flex justify-between py-2 text-xs">
              <dt class="text-ink-500">推理设备</dt>
              <dd class="text-warn-600">未绑定加速卡</dd>
            </div>
          </dl>
          <p class="mt-2 text-[11px] leading-5 text-ink-400">
            接入真实节点后，此处展示实际运行时版本、设备型号与可用算力。
          </p>
        </PanelCard>
      </div>
    </template>

    <AppModal v-model:open="infoOpen" :title="activeModel?.name ?? '模型信息'" size="md">
      <div v-if="activeModel" class="flex flex-col gap-4">
        <div class="flex items-center justify-between">
          <div class="flex items-center gap-2">
            <AppTag mono>{{ activeModel.version }}</AppTag>
            <AppTag>{{ activeModel.format }}</AppTag>
            <StatusIndicator
              :tone="loadStateMeta[activeModel.loadState].tone"
              :label="loadStateMeta[activeModel.loadState].label"
              variant="pill"
            />
          </div>
          <DemoBadge />
        </div>
        <p class="text-xs leading-6 text-ink-600">{{ activeModel.description }}</p>
        <dl class="divide-y divide-line/70 rounded-md border border-line">
          <div class="flex justify-between px-3 py-2 text-xs">
            <dt class="text-ink-500">模型编号</dt>
            <dd class="font-mono text-[11px] text-ink-800">{{ activeModel.id }}</dd>
          </div>
          <div class="flex justify-between px-3 py-2 text-xs">
            <dt class="text-ink-500">文件状态</dt>
            <dd :class="activeModel.fileState === 'verified' ? 'text-ok-600' : 'text-danger-600'">
              {{ activeModel.fileState === 'verified' ? '已校验' : '文件缺失' }}
            </dd>
          </div>
          <div class="flex justify-between px-3 py-2 text-xs">
            <dt class="text-ink-500">文件大小</dt>
            <dd class="tnum text-ink-800">{{ activeModel.sizeMb ? `${activeModel.sizeMb} MB` : '—' }}</dd>
          </div>
          <div class="flex justify-between px-3 py-2 text-xs">
            <dt class="text-ink-500">更新时间</dt>
            <dd class="tnum text-ink-800">{{ new Date(activeModel.updatedAt).toLocaleString('zh-CN') }}</dd>
          </div>
          <div class="flex justify-between px-3 py-2 text-xs">
            <dt class="text-ink-500">输入规格</dt>
            <dd class="text-ink-300">待模型提供方确认</dd>
          </div>
        </dl>
        <p class="rounded-sm bg-surface-muted/70 px-3 py-2 text-[11px] leading-5 text-ink-500">
          模型信息为演示记录。真实接入时，输入尺寸、预处理参数与阈值将由模型清单文件提供。
        </p>
      </div>
      <template #footer>
        <AppButton size="sm" @click="infoOpen = false">关闭</AppButton>
      </template>
    </AppModal>

    <AppModal
      v-model:open="importOpen"
      title="导入识别模型"
      description="上传模型文件并登记元信息。演示版本不会真正写入模型仓库。"
      size="md"
    >
      <div class="flex flex-col gap-3.5">
        <div class="rounded-md border border-dashed border-line-strong/70 bg-surface-muted/40 px-4 py-8 text-center">
          <UploadCloud class="mx-auto h-5 w-5 text-ink-300" />
          <p class="mt-2 text-xs text-ink-600">拖拽模型文件到此处，或点击选择文件</p>
          <p class="mt-1 text-[11px] text-ink-400">支持 .onnx / .pt / .engine，单个文件不超过 500 MB</p>
        </div>
        <div class="grid grid-cols-2 gap-3 text-xs">
          <div class="rounded-sm border border-line px-3 py-2">
            <p class="text-[11px] text-ink-400">存储位置</p>
            <p class="mt-1 font-mono text-[11px] text-ink-700">models/video/</p>
          </div>
          <div class="rounded-sm border border-line px-3 py-2">
            <p class="text-[11px] text-ink-400">校验方式</p>
            <p class="mt-1 text-[11px] text-ink-700">SHA-256 文件校验</p>
          </div>
        </div>
        <p class="rounded-sm bg-warn-100/50 px-2.5 py-2 text-[11px] leading-5 text-warn-600">
          演示环境未开放文件上传，接入真实模型仓库后可用。
        </p>
      </div>
      <template #footer>
        <AppButton size="sm" @click="importOpen = false">取消</AppButton>
        <AppButton
          size="sm"
          variant="primary"
          @click="
            importOpen = false;
            ui.notify('演示环境未上传模型文件', {
              description: '请将真实权重放入 models/ 目录，并通过后端管理接口登记。',
              tone: 'warn',
            })
          "
        >
          确认导入
        </AppButton>
      </template>
    </AppModal>
  </div>
</template>
