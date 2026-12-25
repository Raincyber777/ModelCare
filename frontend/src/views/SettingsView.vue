<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import {
  Bell,
  Building2,
  Cpu,
  Database,
  KeyRound,
  Save,
  Settings2,
  ShieldAlert,
  UserRound,
  Video,
  AudioLines,
} from 'lucide-vue-next'
import PageHeader from '@/components/PageHeader.vue'
import DemoBadge from '@/components/DemoBadge.vue'
import StatusIndicator from '@/components/StatusIndicator.vue'
import AppButton from '@/components/ui/AppButton.vue'
import AppInput from '@/components/ui/AppInput.vue'
import AppSelect from '@/components/ui/AppSelect.vue'
import AppSwitch from '@/components/ui/AppSwitch.vue'
import AppTag from '@/components/ui/AppTag.vue'
import { useUiStore } from '@/stores/ui'
import { useSessionStore } from '@/stores/session'
import { cn } from '@/utils/cn'

const ui = useUiStore()
const session = useSessionStore()

type SectionKey = 'basic' | 'video' | 'audio' | 'inference' | 'cache' | 'notify' | 'account'

const sections = [
  { key: 'basic' as SectionKey, label: '基础设置', desc: '机构与区域信息', icon: Building2 },
  { key: 'video' as SectionKey, label: '视频参数', desc: '抽帧与解码', icon: Video },
  { key: 'audio' as SectionKey, label: '音频参数', desc: '采样与窗口', icon: AudioLines },
  { key: 'inference' as SectionKey, label: '推理参数', desc: '阈值与设备', icon: Cpu },
  { key: 'cache' as SectionKey, label: '数据缓存', desc: '容量与续传', icon: Database },
  { key: 'notify' as SectionKey, label: '通知设置', desc: '告警触达', icon: Bell },
  { key: 'account' as SectionKey, label: '用户信息', desc: '账号与密码', icon: UserRound },
]

const active = ref<SectionKey>('basic')

const settings = reactive({
  orgName: '演示照护机构',
  campus: '东区照护单元',
  timezone: 'Asia/Shanghai',
  locale: 'zh-CN',
  dateFormat: 'YYYY-MM-DD',
  resolution: '1280×720',
  sampleFps: 5,
  maxStreams: 8,
  preprocess: '640×640',
  audioSampleRate: '16000',
  audioWindow: 2,
  audioSensitivity: 62,
  confidenceThreshold: 0.8,
  reviewEnabled: true,
  batchSize: 4,
  cacheLimit: 8,
  retentionDays: 30,
  autoResume: true,
  uploadConcurrency: 2,
  retryLimit: 3,
  notifyDeviceOffline: true,
  notifySyncFail: true,
  notifyReviewBacklog: true,
  notifyDailyDigest: false,
})

const dirty = reactive<Record<SectionKey, boolean>>({
  basic: false,
  video: false,
  audio: false,
  inference: false,
  cache: false,
  notify: false,
  account: false,
})

const password = reactive({ current: '', next: '', confirm: '' })
const passwordError = ref('')

const activeSection = computed(() => sections.find((s) => s.key === active.value)!)

function mark(section: SectionKey) {
  dirty[section] = true
}

function save(section: SectionKey, label: string) {
  dirty[section] = false
  ui.notify(`${label}已保存`, {
    description: '演示模式：配置保存在前端会话内，刷新页面后恢复默认值。',
    tone: 'ok',
  })
}

function savePassword() {
  passwordError.value = ''
  if (password.next.length < 6) {
    passwordError.value = '新密码长度不少于 6 位'
    return
  }
  if (password.next !== password.confirm) {
    passwordError.value = '两次输入的新密码不一致'
    return
  }
  password.current = ''
  password.next = ''
  password.confirm = ''
  dirty.account = false
  ui.notify('密码已更新（演示）', {
    description: '演示环境未接入统一认证，密码修改不会真正生效。',
    tone: 'warn',
  })
}

const thresholdPercent = computed(() => Math.round(settings.confidenceThreshold * 100))
</script>

<template>
  <div class="mx-auto max-w-[1440px]">
    <PageHeader
      eyebrow="System Settings"
      title="系统设置"
      description="机构基础信息、采集参数、推理阈值与同步策略。当前仅开放与照护行为识别直接相关的配置项。"
    >
      <template #actions>
        <DemoBadge text="演示配置" />
        <AppTag tone="neutral"><Settings2 class="h-3 w-3" />修改仅保存在前端会话</AppTag>
      </template>
    </PageHeader>

    <div class="mt-5 grid grid-cols-1 gap-4 lg:grid-cols-[228px_minmax(0,1fr)]">
      <!-- 侧边设置导航 -->
      <nav class="flex flex-col gap-1 rounded-lg border border-line bg-surface p-1.5 shadow-sm lg:sticky lg:top-[78px] lg:self-start">
        <button
          v-for="section in sections"
          :key="section.key"
          :class="
            cn(
              'flex items-start gap-2.5 rounded-sm px-2.5 py-2 text-left transition-colors',
              active === section.key ? 'bg-brand-50 text-brand-800' : 'text-ink-600 hover:bg-surface-muted',
            )
          "
          @click="active = section.key"
        >
          <component
            :is="section.icon"
            class="mt-0.5 h-4 w-4 shrink-0"
            :class="active === section.key ? 'text-brand-600' : 'text-ink-400'"
          />
          <span class="min-w-0">
            <span class="flex items-center gap-1.5 text-[13px] font-medium">
              {{ section.label }}
              <span v-if="dirty[section.key]" class="h-1 w-1 rounded-full bg-warn-500" />
            </span>
            <span class="mt-0.5 block text-[10px] text-ink-400">{{ section.desc }}</span>
          </span>
        </button>
      </nav>

      <!-- 配置面板 -->
      <section class="rounded-lg border border-line bg-surface shadow-sm">
        <header class="flex items-start justify-between gap-3 border-b border-line/80 px-5 py-4">
          <div>
            <h2 class="text-[15px] font-semibold text-ink-900">{{ activeSection.label }}</h2>
            <p class="mt-0.5 text-xs text-ink-500">{{ activeSection.desc }} · 变更后需保存</p>
          </div>
          <AppButton
            v-if="active !== 'account'"
            size="sm"
            variant="primary"
            :disabled="!dirty[active]"
            @click="save(active, activeSection.label)"
          >
            <template #icon><Save class="h-3.5 w-3.5" /></template>
            保存
          </AppButton>
        </header>

        <Transition name="fade" mode="out-in">
          <div :key="active" class="px-5 py-5">
            <!-- 基础 -->
            <div v-if="active === 'basic'" class="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div class="sm:col-span-2">
                <label class="mb-1.5 block text-xs font-medium text-ink-600">机构名称</label>
                <AppInput v-model="settings.orgName" @input="mark('basic')" />
                <p class="mt-1 text-[11px] text-ink-400">显示在登录页与导出文件抬头</p>
              </div>
              <div>
                <label class="mb-1.5 block text-xs font-medium text-ink-600">照护单元</label>
                <AppInput v-model="settings.campus" @input="mark('basic')" />
              </div>
              <div>
                <label class="mb-1.5 block text-xs font-medium text-ink-600">时区</label>
                <AppSelect
                  v-model="settings.timezone"
                  :options="[
                    { label: 'Asia/Shanghai (UTC+8)', value: 'Asia/Shanghai' },
                    { label: 'Asia/Tokyo (UTC+9)', value: 'Asia/Tokyo' },
                  ]"
                  @update:model-value="mark('basic')"
                />
              </div>
              <div>
                <label class="mb-1.5 block text-xs font-medium text-ink-600">界面语言</label>
                <AppSelect
                  v-model="settings.locale"
                  :options="[{ label: '简体中文', value: 'zh-CN' }]"
                  @update:model-value="mark('basic')"
                />
              </div>
              <div>
                <label class="mb-1.5 block text-xs font-medium text-ink-600">日期格式</label>
                <AppSelect
                  v-model="settings.dateFormat"
                  :options="[
                    { label: 'YYYY-MM-DD', value: 'YYYY-MM-DD' },
                    { label: 'YYYY/MM/DD', value: 'YYYY/MM/DD' },
                  ]"
                  @update:model-value="mark('basic')"
                />
              </div>
            </div>

            <!-- 视频 -->
            <div v-else-if="active === 'video'" class="flex flex-col gap-5">
              <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label class="mb-1.5 block text-xs font-medium text-ink-600">默认输出分辨率</label>
                  <AppSelect
                    v-model="settings.resolution"
                    :options="[
                      { label: '1920×1080 (1080p)', value: '1920×1080' },
                      { label: '1280×720 (720p)', value: '1280×720' },
                      { label: '640×360 (360p)', value: '640×360' },
                    ]"
                    @update:model-value="mark('video')"
                  />
                </div>
                <div>
                  <label class="mb-1.5 block text-xs font-medium text-ink-600">模型输入尺寸</label>
                  <AppSelect
                    v-model="settings.preprocess"
                    :options="[
                      { label: '640 × 640', value: '640×640' },
                      { label: '512 × 512', value: '512×512' },
                    ]"
                    @update:model-value="mark('video')"
                  />
                </div>
              </div>
              <div>
                <div class="mb-1.5 flex items-center justify-between">
                  <label class="text-xs font-medium text-ink-600">抽帧频率</label>
                  <span class="tnum text-xs text-ink-800">{{ settings.sampleFps }} 帧 / 秒</span>
                </div>
                <input
                  v-model.number="settings.sampleFps"
                  type="range"
                  min="1"
                  max="15"
                  step="1"
                  class="slider"
                  @input="mark('video')"
                />
                <p class="mt-1.5 text-[11px] text-ink-400">抽帧越高识别越及时，同时增加边缘算力占用。</p>
              </div>
              <div>
                <div class="mb-1.5 flex items-center justify-between">
                  <label class="text-xs font-medium text-ink-600">单节点最大并发视频路数</label>
                  <span class="tnum text-xs text-ink-800">{{ settings.maxStreams }} 路</span>
                </div>
                <input
                  v-model.number="settings.maxStreams"
                  type="range"
                  min="2"
                  max="16"
                  step="1"
                  class="slider"
                  @input="mark('video')"
                />
              </div>
              <div class="flex items-start gap-2 rounded-sm bg-surface-muted/60 px-3 py-2.5 text-[11px] leading-5 text-ink-500">
                <ShieldAlert class="mt-0.5 h-3.5 w-3.5 shrink-0 text-ink-400" />
                视频解码与抽帧由 ai_engine.video 在边缘侧执行，Django 不承担解码任务。
              </div>
            </div>

            <!-- 音频 -->
            <div v-else-if="active === 'audio'" class="flex flex-col gap-5">
              <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label class="mb-1.5 block text-xs font-medium text-ink-600">采样率</label>
                  <AppSelect
                    v-model="settings.audioSampleRate"
                    :options="[
                      { label: '16 kHz', value: '16000' },
                      { label: '44.1 kHz', value: '44100' },
                      { label: '48 kHz', value: '48000' },
                    ]"
                    @update:model-value="mark('audio')"
                  />
                </div>
                <div>
                  <label class="mb-1.5 block text-xs font-medium text-ink-600">采集设备</label>
                  <AppSelect
                    :options="[{ label: '未接入采集设备', value: 'none' }]"
                    placeholder="未接入"
                    disabled
                  />
                </div>
              </div>
              <div>
                <div class="mb-1.5 flex items-center justify-between">
                  <label class="text-xs font-medium text-ink-600">事件检测窗口</label>
                  <span class="tnum text-xs text-ink-800">{{ settings.audioWindow }} 秒</span>
                </div>
                <input
                  v-model.number="settings.audioWindow"
                  type="range"
                  min="1"
                  max="5"
                  step="0.5"
                  class="slider"
                  @input="mark('audio')"
                />
              </div>
              <div>
                <div class="mb-1.5 flex items-center justify-between">
                  <label class="text-xs font-medium text-ink-600">检测灵敏度</label>
                  <span class="tnum text-xs text-ink-800">{{ settings.audioSensitivity }}%</span>
                </div>
                <input
                  v-model.number="settings.audioSensitivity"
                  type="range"
                  min="20"
                  max="95"
                  class="slider"
                  @input="mark('audio')"
                />
                <p class="mt-1.5 text-[11px] text-ink-400">灵敏度过高会增加环境噪声误报，建议按现场实测调整。</p>
              </div>
              <div class="flex items-center gap-2 rounded-sm bg-warn-100/50 px-3 py-2.5 text-[11px] leading-5 text-warn-600">
                <AudioLines class="h-3.5 w-3.5 shrink-0" />
                音频采集设备未接入，上述参数将在设备接入后生效。
              </div>
            </div>

            <!-- 推理 -->
            <div v-else-if="active === 'inference'" class="flex flex-col gap-5">
              <div>
                <div class="mb-1.5 flex items-center justify-between">
                  <label class="text-xs font-medium text-ink-600">结果置信度阈值</label>
                  <span class="tnum text-xs font-semibold text-brand-700">{{ thresholdPercent }}%</span>
                </div>
                <input
                  v-model.number="settings.confidenceThreshold"
                  type="range"
                  min="0.5"
                  max="0.95"
                  step="0.01"
                  class="slider"
                  @input="mark('inference')"
                />
                <div class="mt-2 flex justify-between text-[10px] text-ink-400">
                  <span>0.50 (更敏感)</span>
                  <span>0.95 (更严格)</span>
                </div>
                <p class="mt-2 text-[11px] leading-5 text-ink-400">
                  低于阈值的识别结果会进入「待复核」队列，不会自动计入统计。
                </p>
              </div>
              <div class="flex items-center justify-between rounded-sm border border-line px-3 py-2.5">
                <div>
                  <p class="text-xs font-medium text-ink-800">启用人工复核队列</p>
                  <p class="mt-0.5 text-[11px] text-ink-400">对待复核结果保留确认 / 误报标记</p>
                </div>
                <AppSwitch v-model="settings.reviewEnabled" @update:model-value="mark('inference')" label="人工复核" />
              </div>
              <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label class="mb-1.5 block text-xs font-medium text-ink-600">推理设备</label>
                  <AppSelect
                    :options="[{ label: '未绑定边缘节点', value: 'none' }]"
                    placeholder="未绑定"
                    disabled
                  />
                  <p class="mt-1 text-[11px] text-ink-400">需在边缘设备中完成硬件信息配置后绑定</p>
                </div>
                <div>
                  <label class="mb-1.5 block text-xs font-medium text-ink-600">推理批大小</label>
                  <AppSelect
                    :model-value="String(settings.batchSize)"
                    :options="[
                      { label: '1', value: '1' },
                      { label: '4', value: '4' },
                      { label: '8', value: '8' },
                    ]"
                    @update:model-value="(v: string) => { settings.batchSize = Number(v); mark('inference') }"
                  />
                </div>
              </div>
            </div>

            <!-- 缓存 -->
            <div v-else-if="active === 'cache'" class="flex flex-col gap-5">
              <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label class="mb-1.5 block text-xs font-medium text-ink-600">缓存容量上限（GB）</label>
                  <AppInput
                    :model-value="String(settings.cacheLimit)"
                    inputmode="numeric"
                    @update:model-value="(v: string) => { settings.cacheLimit = Number(v) || 0; mark('cache') }"
                  />
                </div>
                <div>
                  <label class="mb-1.5 block text-xs font-medium text-ink-600">失败重试次数</label>
                  <AppSelect
                    :model-value="String(settings.retryLimit)"
                    :options="[
                      { label: '1 次', value: '1' },
                      { label: '3 次', value: '3' },
                      { label: '5 次', value: '5' },
                    ]"
                    @update:model-value="(v: string) => { settings.retryLimit = Number(v); mark('cache') }"
                  />
                </div>
              </div>
              <div>
                <div class="mb-1.5 flex items-center justify-between">
                  <label class="text-xs font-medium text-ink-600">数据保留天数</label>
                  <span class="tnum text-xs text-ink-800">{{ settings.retentionDays }} 天</span>
                </div>
                <input
                  v-model.number="settings.retentionDays"
                  type="range"
                  min="7"
                  max="180"
                  step="1"
                  class="slider"
                  @input="mark('cache')"
                />
              </div>
              <div>
                <div class="mb-1.5 flex items-center justify-between">
                  <label class="text-xs font-medium text-ink-600">上传并发批次</label>
                  <span class="tnum text-xs text-ink-800">{{ settings.uploadConcurrency }}</span>
                </div>
                <input
                  v-model.number="settings.uploadConcurrency"
                  type="range"
                  min="1"
                  max="4"
                  class="slider"
                  @input="mark('cache')"
                />
              </div>
              <div class="flex items-center justify-between rounded-sm border border-line px-3 py-2.5">
                <div>
                  <p class="text-xs font-medium text-ink-800">网络恢复后自动续传</p>
                  <p class="mt-0.5 text-[11px] text-ink-400">关闭后需在缓存页面手动触发同步</p>
                </div>
                <AppSwitch v-model="settings.autoResume" @update:model-value="mark('cache')" label="自动续传" />
              </div>
            </div>

            <!-- 通知 -->
            <div v-else-if="active === 'notify'" class="flex flex-col gap-1">
              <div
                v-for="item in [
                  { key: 'notifyDeviceOffline', title: '视频设备离线告警', desc: '视频源断开连接超过 2 分钟时提醒' },
                  { key: 'notifySyncFail', title: '数据同步失败', desc: '批次补传连续失败时提醒' },
                  { key: 'notifyReviewBacklog', title: '待复核积压', desc: '待复核识别结果超过 10 条时提醒' },
                  { key: 'notifyDailyDigest', title: '每日运行摘要', desc: '每天 08:00 推送前一日识别统计' },
                ]"
                :key="item.key"
                class="flex items-center justify-between border-b border-line/60 py-3 last:border-0"
              >
                <div>
                  <p class="text-xs font-medium text-ink-800">{{ item.title }}</p>
                  <p class="mt-0.5 text-[11px] text-ink-400">{{ item.desc }}</p>
                </div>
                <AppSwitch
                  :model-value="settings[item.key as 'notifyDeviceOffline']"
                  :label="item.title"
                  @update:model-value="(v: boolean) => { settings[item.key as 'notifyDeviceOffline'] = v; mark('notify') }"
                />
              </div>
              <div class="mt-3 rounded-sm border border-line bg-surface-muted/40 px-3 py-2.5">
                <p class="text-[11px] font-medium text-ink-700">通知渠道</p>
                <div class="mt-2 flex flex-wrap gap-1.5">
                  <AppTag tone="brand">站内通知 · 已启用</AppTag>
                  <AppTag>短信 · 待配置</AppTag>
                  <AppTag>邮件 · 待配置</AppTag>
                </div>
                <p class="mt-2 text-[11px] leading-5 text-ink-400">
                  外部通知渠道需在部署时配置服务商凭据，当前版本仅实现站内提醒。
                </p>
              </div>
            </div>

            <!-- 用户 -->
            <div v-else class="flex flex-col gap-5">
              <div class="flex items-center gap-3.5 rounded-md border border-line bg-surface-muted/40 px-4 py-3.5">
                <span class="flex h-11 w-11 items-center justify-center rounded-full bg-brand-100 text-sm font-semibold text-brand-700">
                  演
                </span>
                <div>
                  <p class="text-sm font-medium text-ink-900">{{ session.displayName }}</p>
                  <p class="mt-0.5 text-[11px] text-ink-500">{{ session.user?.role }} · 账号 {{ session.user?.account }}</p>
                  <p class="mt-1 flex items-center gap-1 text-[10px] text-ink-400">
                    <StatusIndicator tone="idle" label="演示会话" size="sm" />
                    未接入统一认证
                  </p>
                </div>
              </div>

              <div class="flex flex-col gap-3">
                <h3 class="flex items-center gap-1.5 text-xs font-medium text-ink-700">
                  <KeyRound class="h-3.5 w-3.5 text-ink-400" /> 修改密码
                </h3>
                <AppInput
                  v-model="password.current"
                  type="password"
                  placeholder="当前密码"
                  autocomplete="current-password"
                  @input="dirty.account = true"
                />
                <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
                  <AppInput
                    v-model="password.next"
                    type="password"
                    placeholder="新密码（不少于 6 位）"
                    autocomplete="new-password"
                    @input="dirty.account = true"
                  />
                  <AppInput
                    v-model="password.confirm"
                    type="password"
                    placeholder="确认新密码"
                    autocomplete="new-password"
                    @input="dirty.account = true"
                  />
                </div>
                <p v-if="passwordError" class="text-[11px] text-danger-600">{{ passwordError }}</p>
              </div>

              <div class="flex justify-end gap-2 border-t border-line/70 pt-4">
                <AppButton size="sm" @click="password.current = ''; password.next = ''; password.confirm = ''; passwordError = ''">
                  重置
                </AppButton>
                <AppButton size="sm" variant="primary" :disabled="!dirty.account" @click="savePassword">
                  更新密码
                </AppButton>
              </div>
            </div>
          </div>
        </Transition>
      </section>
    </div>
  </div>
</template>

<style scoped>
.slider {
  width: 100%;
  height: 4px;
  appearance: none;
  border-radius: 999px;
  background: rgb(var(--inset));
  outline: none;
}
.slider::-webkit-slider-thumb {
  appearance: none;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: rgb(var(--brand-800));
  border: 2px solid #fff;
  box-shadow: 0 1px 3px rgba(14, 36, 54, 0.28);
  cursor: pointer;
  transition: transform 0.15s ease;
}
.slider::-webkit-slider-thumb:hover {
  transform: scale(1.12);
}
.slider::-moz-range-thumb {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: rgb(var(--brand-800));
  border: 2px solid #fff;
  cursor: pointer;
}
</style>
