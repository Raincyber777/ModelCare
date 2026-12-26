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
import { api, USE_MOCK } from '@/api'
import type { ModelItem } from '@/types'
import PageHeader from '@/components/PageHeader.vue'
import PanelCard from '@/components/PanelCard.vue'
import StatusIndicator from '@/components/StatusIndicator.vue'
import LoadingState from '@/components/LoadingState.vue'
import AppButton from '@/components/ui/AppButton.vue'
import AppInput from '@/components/ui/AppInput.vue'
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

// 推理后端真实状态：后端按 DASHSCOPE_API_KEY 是否配置判定
const inferenceConnected = ref(false)

const videoModels = computed(() => models.value.filter((m) => m.kind === 'video'))
const audioModels = computed(() => models.value.filter((m) => m.kind === 'audio'))
const loadedCount = computed(() => models.value.filter((m) => m.loadState === 'loaded').length)
const missingModels = computed(() => models.value.filter((m) => m.fileState === 'missing'))

async function load() {
  loading.value = true
  try {
    models.value = await api.listModels()
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  load()
  try {
    inferenceConnected.value = (await api.getSystemInfo()).inferenceConnected
  } catch {
    /* 拉取失败保持「待接入」显示 */
  }
})

// ── 导入模型：选择/拖拽文件 → 上传（进度）→ SHA-256 校验登记 → 刷新列表 ──
const ALLOWED_MODEL_EXTS = ['.onnx', '.pt', '.pth', '.engine', '.plan', '.tflite', '.safetensors']
const fileInput = ref<HTMLInputElement | null>(null)
const selectedFile = ref<File | null>(null)
const importKind = ref<'video' | 'audio'>('video')
const importName = ref('')
const importVersion = ref('')
const importing = ref(false)
const importProgress = ref(0)
const dragOver = ref(false)

function pickFile() {
  fileInput.value?.click()
}

function onFileChosen(e: Event) {
  const input = e.target as HTMLInputElement
  acceptFile(input.files?.[0] ?? null)
  input.value = ''
}

function acceptFile(file: File | null) {
  if (!file) return
  const ext = file.name.slice(file.name.lastIndexOf('.')).toLowerCase()
  if (!ALLOWED_MODEL_EXTS.includes(ext)) {
    ui.notify('不支持的文件类型', {
      description: `「${ext || '无后缀'}」不是有效权重格式，仅支持 ${ALLOWED_MODEL_EXTS.join(' / ')}`,
      tone: 'warn',
    })
    return
  }
  if (file.size > 500 * 1024 * 1024) {
    ui.notify('文件超过 500 MB 上限', { description: file.name, tone: 'warn' })
    return
  }
  selectedFile.value = file
  // 名称/版本从文件名预填：yolov8n-v2.onnx → 名称 yolov8n、版本 v2
  const stem = file.name.slice(0, file.name.lastIndexOf('.'))
  const dash = stem.lastIndexOf('-')
  importName.value = dash > 0 ? stem.slice(0, dash) : stem
  importVersion.value = dash > 0 ? stem.slice(dash + 1) : 'v1.0'
}

function onDrop(e: DragEvent) {
  dragOver.value = false
  acceptFile(e.dataTransfer?.files?.[0] ?? null)
}

async function confirmImport() {
  if (!selectedFile.value || importing.value) return
  importing.value = true
  importProgress.value = 0
  try {
    const created = await api.importModel(
      selectedFile.value,
      {
        kind: importKind.value,
        name: importName.value || undefined,
        version: importVersion.value || undefined,
      },
      (percent) => (importProgress.value = percent),
    )
    ui.notify('模型导入成功', {
      description: `${created.name} ${created.version} · SHA-256 校验通过，已登记注册表`,
      tone: 'ok',
    })
    importOpen.value = false
    selectedFile.value = null
    await load()
  } catch (e) {
    ui.notify('模型导入失败', {
      description: e instanceof Error ? e.message : '请检查后端服务是否已启动',
      tone: 'danger',
    })
  } finally {
    importing.value = false
  }
}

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
        description: USE_MOCK
          ? '加载状态保存在前端 Mock 数据层，未在真实设备上执行。'
          : '状态已写入本地后端模型注册表，真实加载指令由边缘节点执行。',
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
      description="视频与音频识别模型的登记、文件校验与加载状态。行为识别已接入阿里云百炼云端模型，本地权重可经此页导入登记。"
    >
      <template #actions>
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
          <p class="text-[11px] text-ink-500">推理后端</p>
          <p class="mt-1 flex items-baseline gap-1.5">
            <span class="text-md font-semibold" :class="inferenceConnected ? 'text-ok-600' : 'text-warn-600'">
              {{ inferenceConnected ? '云端已接入' : '待接入' }}
            </span>
            <span class="text-[11px] text-ink-400">{{ inferenceConnected ? '阿里云百炼 DashScope' : '未配置 DASHSCOPE_API_KEY' }}</span>
          </p>
        </div>
      </div>

      <div class="mt-4 flex flex-col gap-4">
        <PanelCard
          :title="`视频识别模型 · ${videoModels.length}`"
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
                    <AppTag tone="neutral">精度未测试</AppTag>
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
                  <dd class="mt-0.5" :class="model.runtime ? 'text-ink-700' : 'text-warn-600'">{{ model.runtime ?? '未绑定' }}</dd>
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
                    <AppTag tone="neutral">精度未测试</AppTag>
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
                  <dd class="mt-0.5" :class="model.runtime ? 'text-ink-700' : 'text-warn-600'">{{ model.runtime ?? '未绑定' }}</dd>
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
              本地权重经「导入模型」上传至仓库根目录的
              <code class="rounded-xs bg-surface-muted px-1 font-mono text-[10px] text-ink-700">models/</code>
              目录，后端自动完成 SHA-256 校验并登记注册表；同名同版本重复导入会覆盖旧登记。
            </p>
            <p class="flex items-start gap-2">
              <CheckCircle2 class="mt-0.5 h-3.5 w-3.5 shrink-0 text-ok-500" />
              行为识别与声音判别已接入阿里云百炼云端模型（qwen3-vl-plus / qwen-plus），通过
              DASHSCOPE_API_KEY 调用、无需本地加载；本地权重模型的加载指令由边缘节点执行。
            </p>
            <p v-if="missingModels.length" class="flex items-start gap-2">
              <FileWarning class="mt-0.5 h-3.5 w-3.5 shrink-0 text-warn-500" />
              {{ missingModels.map((m) => `「${m.name}」`).join('、') }}模型文件缺失，无法加载；重新导入对应权重即可修复。
            </p>
          </div>
        </PanelCard>

        <PanelCard title="推理运行时">
          <dl class="divide-y divide-line/70">
            <div class="flex justify-between py-2 text-xs">
              <dt class="text-ink-500">推理后端</dt>
              <dd :class="inferenceConnected ? 'text-ink-800' : 'text-warn-600'">
                {{ inferenceConnected ? '阿里云百炼 DashScope' : '未接入' }}
              </dd>
            </div>
            <div class="flex justify-between py-2 text-xs">
              <dt class="text-ink-500">视觉识别模型</dt>
              <dd :class="inferenceConnected ? 'font-mono text-[11px] text-ink-800' : 'text-ink-300'">
                {{ inferenceConnected ? 'qwen3-vl-plus' : '未检测' }}
              </dd>
            </div>
            <div class="flex justify-between py-2 text-xs">
              <dt class="text-ink-500">音频识别模型</dt>
              <dd :class="inferenceConnected ? 'font-mono text-[11px] text-ink-800' : 'text-ink-300'">
                {{ inferenceConnected ? 'qwen-plus' : '未检测' }}
              </dd>
            </div>
            <div class="flex justify-between py-2 text-xs">
              <dt class="text-ink-500">推理设备</dt>
              <dd :class="inferenceConnected ? 'text-ok-600' : 'text-warn-600'">
                {{ inferenceConnected ? '云端 GPU 集群（阿里云）' : '未绑定加速卡' }}
              </dd>
            </div>
          </dl>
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
          <div class="flex justify-between px-3 py-2 text-xs">
            <dt class="text-ink-500">精度指标</dt>
            <dd class="text-ink-300">未测试 · 暂无数据</dd>
          </div>
          <div class="flex justify-between px-3 py-2 text-xs">
            <dt class="text-ink-500">推理性能</dt>
            <dd class="text-ink-300">未测试 · 暂无数据</dd>
          </div>
        </dl>
      </div>
      <template #footer>
        <AppButton size="sm" @click="infoOpen = false">关闭</AppButton>
      </template>
    </AppModal>

    <AppModal
      v-model:open="importOpen"
      title="导入识别模型"
      description="上传权重文件并登记元信息，后端自动完成 SHA-256 校验。"
      size="md"
    >
      <div class="flex flex-col gap-3.5">
        <input
          ref="fileInput"
          type="file"
          class="hidden"
          accept=".onnx,.pt,.pth,.engine,.plan,.tflite,.safetensors"
          @change="onFileChosen"
        />
        <div
          class="cursor-pointer rounded-md border border-dashed px-4 py-8 text-center transition-colors"
          :class="dragOver ? 'border-brand-500 bg-brand-50/60' : 'border-line-strong/70 bg-surface-muted/40 hover:border-brand-400'"
          role="button"
          tabindex="0"
          @click="pickFile"
          @keydown.enter.prevent="pickFile"
          @dragover.prevent="dragOver = true"
          @dragleave.prevent="dragOver = false"
          @drop.prevent="onDrop"
        >
          <UploadCloud class="mx-auto h-5 w-5" :class="selectedFile ? 'text-ok-500' : 'text-ink-300'" />
          <template v-if="!selectedFile">
            <p class="mt-2 text-xs text-ink-600">拖拽模型文件到此处，或点击选择文件</p>
            <p class="mt-1 text-[11px] text-ink-400">支持 .onnx / .pt / .pth / .engine / .tflite / .safetensors，单个文件不超过 500 MB</p>
          </template>
          <template v-else>
            <p class="mt-2 truncate text-xs font-medium text-ink-800">{{ selectedFile.name }}</p>
            <p class="tnum mt-1 text-[11px] text-ink-400">{{ (selectedFile.size / 1024 / 1024).toFixed(1) }} MB · 点击可重新选择</p>
          </template>
        </div>

        <div v-if="importing" class="flex items-center gap-2.5">
          <div class="h-1.5 flex-1 overflow-hidden rounded-pill bg-surface-muted">
            <div
              class="h-full rounded-pill bg-brand-500 transition-[width] duration-200"
              :style="{ width: `${importProgress}%` }"
            />
          </div>
          <span class="tnum text-[11px] text-ink-500">{{ importProgress }}%</span>
        </div>

        <div class="grid grid-cols-3 gap-3">
          <div>
            <label class="mb-1.5 block text-xs font-medium text-ink-600">模型类型</label>
            <div class="flex rounded-sm border border-line p-0.5">
              <button
                type="button"
                class="flex-1 rounded-xs px-2 py-1.5 text-xs transition-colors"
                :class="importKind === 'video' ? 'bg-brand-600 text-white' : 'text-ink-500 hover:bg-surface-muted'"
                @click="importKind = 'video'"
              >
                视频识别
              </button>
              <button
                type="button"
                class="flex-1 rounded-xs px-2 py-1.5 text-xs transition-colors"
                :class="importKind === 'audio' ? 'bg-teal-600 text-white' : 'text-ink-500 hover:bg-surface-muted'"
                @click="importKind = 'audio'"
              >
                音频识别
              </button>
            </div>
          </div>
          <div>
            <label class="mb-1.5 block text-xs font-medium text-ink-600">模型名称</label>
            <AppInput v-model="importName" size="sm" placeholder="从文件名识别" :disabled="importing" />
          </div>
          <div>
            <label class="mb-1.5 block text-xs font-medium text-ink-600">版本</label>
            <AppInput v-model="importVersion" size="sm" placeholder="v1.0" :disabled="importing" />
          </div>
        </div>

        <div class="grid grid-cols-2 gap-3 text-xs">
          <div class="rounded-sm border border-line px-3 py-2">
            <p class="text-[11px] text-ink-400">存储位置</p>
            <p class="mt-1 font-mono text-[11px] text-ink-700">models/{{ importKind }}/</p>
          </div>
          <div class="rounded-sm border border-line px-3 py-2">
            <p class="text-[11px] text-ink-400">校验方式</p>
            <p class="mt-1 text-[11px] text-ink-700">SHA-256 文件校验（后端流式计算）</p>
          </div>
        </div>
      </div>
      <template #footer>
        <AppButton size="sm" :disabled="importing" @click="importOpen = false">取消</AppButton>
        <AppButton
          size="sm"
          variant="primary"
          :loading="importing"
          :disabled="!selectedFile"
          @click="confirmImport"
        >
          {{ importing ? `上传中 ${importProgress}%` : '确认导入' }}
        </AppButton>
      </template>
    </AppModal>
  </div>
</template>
