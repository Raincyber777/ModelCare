<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import {
  CircleCheck,
  Eye,
  EyeOff,
  Pencil,
  PlugZap,
  Plus,
  RefreshCw,
  Search,
  Trash2,
  Video,
} from 'lucide-vue-next'
import { api } from '@/api'
import type { VideoSource } from '@/types'
import PageHeader from '@/components/PageHeader.vue'
import DataTable, { type DataColumn } from '@/components/DataTable.vue'
import FilterBar from '@/components/FilterBar.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import StatusIndicator from '@/components/StatusIndicator.vue'
import DemoBadge from '@/components/DemoBadge.vue'
import AppInput from '@/components/ui/AppInput.vue'
import AppSelect from '@/components/ui/AppSelect.vue'
import AppButton from '@/components/ui/AppButton.vue'
import AppSwitch from '@/components/ui/AppSwitch.vue'
import AppModal from '@/components/ui/AppModal.vue'
import { formatRelative } from '@/utils/format'
import { deviceStatusMeta } from '@/utils/status'
import { useUiStore } from '@/stores/ui'

const ui = useUiStore()

const sources = ref<VideoSource[]>([])
const loading = ref(true)
const search = ref('')
const statusFilter = ref('')
const areaFilter = ref('')
const revealed = reactive(new Set<string>())
const testingId = ref<string | null>(null)

const modalOpen = ref(false)
const editing = ref<VideoSource | null>(null)
const saving = ref(false)
const formError = ref('')

const deleteTarget = ref<VideoSource | null>(null)
const deleteOpen = ref(false)

const form = reactive({
  name: '',
  area: '',
  rtsp: '',
  resolution: '1280×720',
  recognitionEnabled: true,
})

const columns: DataColumn[] = [
  { key: 'name', label: '设备名称' },
  { key: 'area', label: '护理区域', width: '176px' },
  { key: 'rtsp', label: 'RTSP 地址', width: '232px' },
  { key: 'resolution', label: '分辨率 / 帧率', width: '132px' },
  { key: 'status', label: '连接状态', width: '104px' },
  { key: 'lastConnectedAt', label: '最近连接', width: '100px' },
  { key: 'actions', label: '操作', width: '148px', align: 'right' },
]

const statusOptions = [
  { label: '全部状态', value: '' },
  { label: '在线', value: 'online' },
  { label: '信号劣化', value: 'degraded' },
  { label: '连接中', value: 'connecting' },
  { label: '离线', value: 'offline' },
]

const resolutionOptions = [
  { label: '1920×1080 (1080p)', value: '1920×1080' },
  { label: '1280×720 (720p)', value: '1280×720' },
  { label: '640×360 (360p)', value: '640×360' },
]

const areaOptions = computed(() => {
  const set = new Set(sources.value.map((s) => s.area))
  return [
    { label: '全部区域', value: '' },
    ...Array.from(set).map((a) => ({ label: a, value: a })),
  ]
})

const formAreaOptions = computed(() =>
  Array.from(new Set(sources.value.map((s) => s.area))).map((a) => ({ label: a, value: a })),
)

const filtered = computed(() =>
  sources.value.filter((s) => {
    const keyword = search.value.trim().toLowerCase()
    if (keyword && !`${s.name} ${s.area} ${s.id}`.toLowerCase().includes(keyword)) return false
    if (statusFilter.value && s.status !== statusFilter.value) return false
    if (areaFilter.value && s.area !== areaFilter.value) return false
    return true
  }),
)

const counts = computed(() => ({
  online: sources.value.filter((s) => s.status === 'online').length,
  degraded: sources.value.filter((s) => s.status === 'degraded').length,
  connecting: sources.value.filter((s) => s.status === 'connecting').length,
  offline: sources.value.filter((s) => s.status === 'offline').length,
}))

async function load() {
  loading.value = true
  try {
    sources.value = await api.listSources()
  } finally {
    loading.value = false
  }
}

onMounted(load)

function reset() {
  search.value = ''
  statusFilter.value = ''
  areaFilter.value = ''
}

function maskAddress(rtsp: string, id: string) {
  if (revealed.has(id)) return rtsp
  try {
    const url = new URL(rtsp)
    const tail = url.pathname.split('/').filter(Boolean).pop() ?? 'stream'
    return `${url.protocol}//••••:••••@${url.hostname.replace(/^\d+\.\d+\.\d+/, '•••.•••.•••')}:••••/…/${tail}`
  } catch {
    return '••••••••'
  }
}

function toggleReveal(id: string) {
  if (revealed.has(id)) revealed.delete(id)
  else revealed.add(id)
}

function openCreate() {
  editing.value = null
  form.name = ''
  form.area = formAreaOptions.value[0]?.value ?? ''
  form.rtsp = 'rtsp://'
  form.resolution = '1280×720'
  form.recognitionEnabled = true
  formError.value = ''
  modalOpen.value = true
}

function openEdit(source: VideoSource) {
  editing.value = source
  form.name = source.name
  form.area = source.area
  form.rtsp = source.rtsp
  form.resolution = source.resolution
  form.recognitionEnabled = source.recognitionEnabled
  formError.value = ''
  modalOpen.value = true
}

async function submit() {
  if (!form.name.trim()) {
    formError.value = '请输入设备名称'
    return
  }
  if (!form.rtsp.startsWith('rtsp://') || form.rtsp.length < 12) {
    formError.value = 'RTSP 地址需以 rtsp:// 开头，并包含完整流路径'
    return
  }
  if (!form.area) {
    formError.value = '请选择所属护理区域'
    return
  }
  saving.value = true
  formError.value = ''
  try {
    if (editing.value) {
      await api.updateSource(editing.value.id, { ...form })
      ui.notify('视频源已更新', { description: '演示模式：配置保存在前端 Mock 数据层。', tone: 'ok' })
    } else {
      await api.createSource({ ...form })
      ui.notify('视频源已创建', {
        description: '演示模式：新设备会显示为「连接中」，不会真正建立 RTSP 连接。',
        tone: 'ok',
      })
    }
    modalOpen.value = false
    await load()
  } catch (e) {
    formError.value = e instanceof Error ? e.message : '保存失败'
  } finally {
    saving.value = false
  }
}

function askDelete(source: VideoSource) {
  deleteTarget.value = source
  deleteOpen.value = true
}

async function confirmDelete() {
  if (!deleteTarget.value) return
  await api.deleteSource(deleteTarget.value.id)
  deleteOpen.value = false
  ui.notify('视频源已删除', { description: deleteTarget.value.name, tone: 'ok' })
  deleteTarget.value = null
  await load()
}

async function testConnection(source: VideoSource) {
  testingId.value = source.id
  try {
    const result = await api.testSource(source.id)
    ui.notify(result.ok ? '连接测试成功' : '连接测试失败', {
      description: result.message,
      tone: result.ok ? 'ok' : 'danger',
    })
  } finally {
    testingId.value = null
  }
}
</script>

<template>
  <div class="mx-auto max-w-[1600px]">
    <PageHeader
      eyebrow="Video Sources"
      title="视频设备管理"
      description="维护接入平台的 RTSP 视频源、护理区域归属与识别开关。RTSP 凭据默认脱敏展示。"
    >
      <template #actions>
        <DemoBadge text="演示设备" />
        <AppButton size="sm" @click="load">
          <template #icon><RefreshCw class="h-3.5 w-3.5" /></template>
          刷新
        </AppButton>
        <AppButton size="sm" variant="primary" @click="openCreate">
          <template #icon><Plus class="h-3.5 w-3.5" /></template>
          新增视频源
        </AppButton>
      </template>
    </PageHeader>

    <!-- 状态条 -->
    <div class="mt-4 flex flex-wrap items-center gap-2">
      <span class="flex items-center gap-1.5 rounded-sm border border-line bg-surface px-2.5 py-1.5 text-xs text-ink-600">
        <Video class="h-3.5 w-3.5 text-ink-400" />
        共 <b class="tnum font-semibold text-ink-900">{{ sources.length }}</b> 路视频源
      </span>
      <span class="flex items-center gap-1.5 rounded-sm border border-ok-500/20 bg-ok-100/50 px-2.5 py-1.5 text-xs text-ok-600">
        <span class="h-1.5 w-1.5 rounded-full bg-ok-500" />在线 {{ counts.online }}
      </span>
      <span class="flex items-center gap-1.5 rounded-sm border border-warn-500/20 bg-warn-100/50 px-2.5 py-1.5 text-xs text-warn-600">
        <span class="h-1.5 w-1.5 rounded-full bg-warn-500" />信号劣化 {{ counts.degraded }}
      </span>
      <span class="flex items-center gap-1.5 rounded-sm border border-brand-500/20 bg-brand-50 px-2.5 py-1.5 text-xs text-brand-600">
        <span class="h-1.5 w-1.5 rounded-full bg-brand-500" />连接中 {{ counts.connecting }}
      </span>
      <span class="flex items-center gap-1.5 rounded-sm border border-danger-500/20 bg-danger-100/50 px-2.5 py-1.5 text-xs text-danger-600">
        <span class="h-1.5 w-1.5 rounded-full bg-danger-500" />离线 {{ counts.offline }}
      </span>
      <span class="ml-auto text-[11px] text-ink-400">连接状态由边缘节点上报，演示数据不会自动刷新</span>
    </div>

    <div class="mt-3">
      <FilterBar :hint="`筛选出 ${filtered.length} 路`" @reset="reset">
        <template #search>
          <AppInput v-model="search" placeholder="搜索设备名称、区域或编号" size="sm" prefix-icon>
            <template #prefix><Search class="h-3.5 w-3.5" /></template>
          </AppInput>
        </template>
        <div class="w-[136px]">
          <AppSelect v-model="statusFilter" :options="statusOptions" size="sm" aria-label="连接状态" />
        </div>
        <div class="w-[190px]">
          <AppSelect v-model="areaFilter" :options="areaOptions" size="sm" aria-label="护理区域" />
        </div>
        <template #actions>
          <AppButton size="sm" variant="ghost" @click="revealed.clear()">
            <template #icon><EyeOff class="h-3.5 w-3.5" /></template>
            隐藏全部地址
          </AppButton>
        </template>
      </FilterBar>

      <div class="mt-3 panel px-1 pb-4 pt-1">
        <DataTable :columns="columns" :rows="filtered" :loading="loading" dense>
          <template #cell-name="{ row }">
            <div class="flex items-center gap-2.5">
              <span class="flex h-7 w-7 shrink-0 items-center justify-center rounded-xs border border-line bg-surface-muted/60 text-ink-400">
                <Video class="h-3.5 w-3.5" />
              </span>
              <div class="min-w-0">
                <p class="truncate text-[13px] font-medium text-ink-900">{{ row.name }}</p>
                <p class="font-mono text-[10px] text-ink-300">{{ row.id }}</p>
              </div>
            </div>
          </template>

          <template #cell-area="{ row }">
            <span class="text-xs text-ink-600">{{ row.area }}</span>
          </template>

          <template #cell-rtsp="{ row }">
            <div class="flex items-center gap-1.5">
              <code class="block max-w-[176px] truncate rounded-xs bg-surface-muted/70 px-1.5 py-0.5 font-mono text-[10px] text-ink-500">
                {{ maskAddress(row.rtsp, row.id) }}
              </code>
              <button
                class="text-ink-400 transition-colors hover:text-ink-800"
                :title="revealed.has(row.id) ? '隐藏地址' : '显示地址'"
                @click="toggleReveal(row.id)"
              >
                <EyeOff v-if="revealed.has(row.id)" class="h-3.5 w-3.5" />
                <Eye v-else class="h-3.5 w-3.5" />
              </button>
            </div>
          </template>

          <template #cell-resolution="{ row }">
            <div>
              <p class="tnum font-mono text-[11px] text-ink-800">{{ row.resolution }}</p>
              <p class="tnum text-[10px] text-ink-400">{{ row.fps }} FPS</p>
            </div>
          </template>

          <template #cell-status="{ row }">
            <StatusIndicator
              :tone="deviceStatusMeta[row.status].tone"
              :label="deviceStatusMeta[row.status].label"
              variant="pill"
            />
          </template>

          <template #cell-lastConnectedAt="{ row }">
            <span class="text-[11px] text-ink-500">{{ formatRelative(row.lastConnectedAt) }}</span>
          </template>

          <template #cell-actions="{ row }">
            <div class="flex items-center justify-end gap-1">
              <AppButton size="sm" variant="ghost" :loading="testingId === row.id" @click="testConnection(row)">
                <template #icon><PlugZap class="h-3.5 w-3.5" /></template>
                测试
              </AppButton>
              <button
                class="rounded-xs p-1.5 text-ink-400 transition-colors hover:bg-inset hover:text-ink-900"
                title="编辑"
                @click="openEdit(row)"
              >
                <Pencil class="h-3.5 w-3.5" />
              </button>
              <button
                class="rounded-xs p-1.5 text-ink-400 transition-colors hover:bg-danger-100 hover:text-danger-600"
                title="删除"
                @click="askDelete(row)"
              >
                <Trash2 class="h-3.5 w-3.5" />
              </button>
            </div>
          </template>
        </DataTable>
      </div>

      <p class="mt-3 flex items-start gap-1.5 text-[11px] leading-5 text-ink-400">
        <CircleCheck class="mt-0.5 h-3 w-3 shrink-0" />
        「测试连接」在演示模式下仅返回模拟结果，不会真正发起 RTSP 握手；真实握手由 ai_engine.video 模块执行。
      </p>
    </div>

    <!-- 新增 / 编辑 -->
    <AppModal
      v-model:open="modalOpen"
      :title="editing ? '编辑视频源' : '新增视频源'"
      description="填写 RTSP 拉流地址与所属护理区域。凭据将以脱敏形式展示在列表中。"
      size="lg"
    >
      <div class="grid grid-cols-1 gap-3.5 sm:grid-cols-2">
        <div class="sm:col-span-2">
          <label class="mb-1.5 block text-xs font-medium text-ink-600">设备名称 <span class="text-danger-500">*</span></label>
          <AppInput v-model="form.name" placeholder="例如：起居厅 · 主视角" :invalid="formError.includes('名称')" />
        </div>
        <div>
          <label class="mb-1.5 block text-xs font-medium text-ink-600">所属护理区域 <span class="text-danger-500">*</span></label>
          <AppSelect v-model="form.area" :options="formAreaOptions" placeholder="请选择区域" :invalid="formError.includes('区域')" />
        </div>
        <div>
          <label class="mb-1.5 block text-xs font-medium text-ink-600">分辨率</label>
          <AppSelect v-model="form.resolution" :options="resolutionOptions" />
        </div>
        <div class="sm:col-span-2">
          <label class="mb-1.5 block text-xs font-medium text-ink-600">RTSP 地址 <span class="text-danger-500">*</span></label>
          <AppInput v-model="form.rtsp" placeholder="rtsp://用户名:密码@内网地址:554/live/ch01" :invalid="formError.includes('RTSP')" />
          <p class="mt-1 text-[11px] text-ink-400">
            示例格式：rtsp://viewer:password@192.168.10.21:554/live/ch01
          </p>
        </div>
        <div class="sm:col-span-2 flex items-center justify-between rounded-sm border border-line bg-surface-muted/50 px-3 py-2.5">
          <div>
            <p class="text-xs font-medium text-ink-800">启用行为识别</p>
            <p class="mt-0.5 text-[11px] text-ink-400">关闭后该视频源仍可预览，但不产生识别事件</p>
          </div>
          <AppSwitch v-model="form.recognitionEnabled" label="启用行为识别" />
        </div>
      </div>

      <p
        v-if="formError"
        class="mt-3 rounded-sm border border-danger-500/25 bg-danger-100/60 px-3 py-2 text-xs text-danger-600"
      >
        {{ formError }}
      </p>
      <p class="mt-3 flex items-center gap-1.5 rounded-sm bg-surface-muted/70 px-3 py-2 text-[11px] text-ink-500">
        <DemoBadge text="演示表单" :icon="false" />
        新增/编辑仅写入前端演示数据层，刷新浏览器后恢复初始演示数据。
      </p>

      <template #footer>
        <AppButton size="sm" @click="modalOpen = false">取消</AppButton>
        <AppButton size="sm" variant="primary" :loading="saving" @click="submit">
          {{ editing ? '保存修改' : '创建视频源' }}
        </AppButton>
      </template>
    </AppModal>

    <ConfirmDialog
      v-model:open="deleteOpen"
      title="删除视频源"
      :description="`确认删除「${deleteTarget?.name ?? ''}」？该操作会移除演示数据中的设备记录，识别事件中的历史来源信息不会改变。`"
      confirm-text="删除"
      @confirm="confirmDelete"
    />
  </div>
</template>
