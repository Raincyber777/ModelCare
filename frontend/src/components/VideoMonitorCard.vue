<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import {
  AudioLines,
  Maximize2,
  MonitorPlay,
  PauseCircle,
  Radio,
  TriangleAlert,
  Upload,
  VideoOff,
  VolumeX,
} from 'lucide-vue-next'
import { api } from '@/api'
import type { RecognitionEvent, VideoSource } from '@/types'
import { audioTypeLabel, deviceStatusMeta } from '@/utils/status'
import { computeAudioFeatures } from '@/utils/audioFeatures'
import { cn } from '@/utils/cn'

const props = withDefaults(
  defineProps<{
    source: VideoSource
    active?: boolean
    selected?: boolean
    /** 演示回放：本地视频对象 URL，为空时渲染通道占位 */
    demo?: { url: string; fileName: string } | null
  }>(),
  { active: false, selected: false, demo: null },
)

const emit = defineEmits<{
  select: [source: VideoSource]
  expand: [source: VideoSource]
  'demo-file': [file: File]
  'demo-stop': []
  'frame-analyzed': [result: FrameAnalysisResult]
  'audio-analyzed': [result: AudioAnalyzeResult]
}>()

interface FrameAnalysisResult {
  detected: boolean
  extended?: boolean
  reason?: string
  event?: RecognitionEvent
}

interface AudioAnalyzeResult {
  detected: boolean
  type?: string
  confidence?: number
  eventId?: string
}

const FRAME_INTERVAL = 6000
const AUDIO_INTERVAL = 8000
const AUDIO_START_DELAY = 3000
/** 低于该平均音量视为安静片段，跳过音频分析调用 */
const SILENCE_THRESHOLD = 0.02
const FRAME_WIDTH = 480

const effectiveStatus = computed(() => (props.demo ? 'online' : props.source.status))
const streaming = computed(() => effectiveStatus.value === 'online' || effectiveStatus.value === 'degraded')
const offline = computed(() => effectiveStatus.value === 'offline')
const connecting = computed(() => effectiveStatus.value === 'connecting')

const channel = computed(() => {
  const digits = props.source.id.replace(/\D/g, '')
  return `CH-${(digits || '00').padStart(2, '0')}`
})

const statusTone = computed(() => {
  if (effectiveStatus.value === 'online') return 'bg-ok-500/25 text-ok-300 border-ok-500/50'
  if (effectiveStatus.value === 'degraded') return 'bg-warn-500/25 text-warn-300 border-warn-500/50'
  if (effectiveStatus.value === 'connecting') return 'bg-brand-500/25 text-brand-300 border-brand-500/50'
  return 'bg-danger-500/25 text-danger-300 border-danger-500/50'
})

const dotTone = computed(() => {
  if (effectiveStatus.value === 'online') return 'bg-ok-500'
  if (effectiveStatus.value === 'degraded') return 'bg-warn-500'
  if (effectiveStatus.value === 'connecting') return 'bg-brand-500'
  return 'bg-danger-500'
})

const centerTitle = computed(() => {
  if (offline.value) return '视频源离线'
  if (connecting.value) return '正在建立视频连接'
  return '通道已就绪 · 等待视频流'
})

const centerHint = computed(() => {
  if (offline.value) return props.source.note ?? '未获取到可用视频流，请检查设备供电与网络。'
  if (connecting.value) return props.source.note ?? '正在尝试与视频源完成 RTSP 会话握手。'
  return '尚未接入真实 RTSP 流，此处不展示任何模拟画面。'
})

/* —— 演示回放：抽帧分析 + 音轨分析 —— */
const videoEl = ref<HTMLVideoElement | null>(null)
const fileInput = ref<HTMLInputElement | null>(null)
const analyzing = ref(false)
const mutedByPolicy = ref(false)
const lastAnalysis = ref('')
const lastAudio = ref('')
let frameTimer: number | undefined
let audioTimer: number | undefined
let audioStartTimer: number | undefined
let audioCtx: AudioContext | null = null
let audioAnalyser: AnalyserNode | null = null
let captureCanvas: HTMLCanvasElement | null = null

watch(
  () => props.demo?.url,
  (url) => {
    teardown()
    if (url) {
      lastAnalysis.value = '等待首次画面分析…'
      lastAudio.value = ''
      frameTimer = window.setInterval(captureAndAnalyze, FRAME_INTERVAL)
      audioStartTimer = window.setTimeout(() => {
        audioTimer = window.setInterval(analyzeVideoAudio, AUDIO_INTERVAL)
      }, AUDIO_START_DELAY)
    }
  },
  { immediate: true },
)

onBeforeUnmount(teardown)

function teardown() {
  if (frameTimer) window.clearInterval(frameTimer)
  if (audioTimer) window.clearInterval(audioTimer)
  if (audioStartTimer) window.clearTimeout(audioStartTimer)
  frameTimer = audioTimer = audioStartTimer = undefined
  audioAnalyser = null
  audioCtx?.close().catch(() => {})
  audioCtx = null
  analyzing.value = false
  mutedByPolicy.value = false
  lastAnalysis.value = ''
  lastAudio.value = ''
}

function onFileChange(e: Event) {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (file) emit('demo-file', file)
}

/** 自动播放：优先带声播放（供音轨分析），被浏览器策略阻止则静音播放 */
async function attemptPlay() {
  const v = videoEl.value
  if (!v) return
  try {
    v.muted = false
    await v.play()
    mutedByPolicy.value = false
  } catch {
    v.muted = true
    mutedByPolicy.value = true
    try {
      await v.play()
    } catch {
      /* 自动播放被彻底阻止，等待用户操作 */
    }
  }
  captureAndAnalyze()
}

function unmute() {
  if (videoEl.value) videoEl.value.muted = false
  mutedByPolicy.value = false
}

/** 视频开始播放后挂接 Web Audio 图：音轨既外放又供特征分析 */
function setupAudioGraph() {
  if (audioCtx || !videoEl.value) return
  try {
    const ctx = new AudioContext()
    const src = ctx.createMediaElementSource(videoEl.value)
    const analyser = ctx.createAnalyser()
    analyser.fftSize = 256
    src.connect(analyser)
    analyser.connect(ctx.destination)
    audioCtx = ctx
    audioAnalyser = analyser
    if (ctx.state === 'suspended') ctx.resume().catch(() => {})
  } catch {
    audioCtx = null
    audioAnalyser = null
  }
}

async function captureAndAnalyze() {
  const v = videoEl.value
  if (!v || props.demo === null || v.readyState < 2 || analyzing.value) return
  analyzing.value = true
  try {
    const width = FRAME_WIDTH
    const height = Math.round((v.videoHeight / v.videoWidth) * width) || 270
    captureCanvas ??= document.createElement('canvas')
    captureCanvas.width = width
    captureCanvas.height = height
    const ctx = captureCanvas.getContext('2d')
    if (!ctx) return
    ctx.drawImage(v, 0, 0, width, height)
    const frame = (captureCanvas.toDataURL('image/jpeg', 0.65).split(',')[1] ?? '') as string
    if (!frame) return

    const result = await api.analyzeVideoFrame({
      frame,
      sourceId: props.source.id,
      timestampSec: v.currentTime,
    })
    if (result.detected && result.event) {
      lastAnalysis.value = `识别到${result.event.categoryName} ${Math.round(result.event.confidence * 100)}%`
      emit('frame-analyzed', result)
    } else {
      lastAnalysis.value = result.reason ? `无事件：${result.reason}` : '未识别到已配置行为'
    }
  } catch (e) {
    const status = (e as { response?: { status?: number } } | null)?.response?.status
    lastAnalysis.value =
      status === 404
        ? '识别接口不可用（404）——请重启后端加载识别接口'
        : e instanceof Error
          ? e.message
          : '画面分析请求失败'
  } finally {
    analyzing.value = false
  }
}

async function analyzeVideoAudio() {
  if (!audioAnalyser || !videoEl.value || videoEl.value.muted) return
  const { volume, peak, frequency } = computeAudioFeatures(audioAnalyser)
  if (volume < SILENCE_THRESHOLD) {
    lastAudio.value = '音轨安静'
    return
  }
  try {
    const result = await api.analyzeAudio({ volume, peak, frequency, duration: 8 })
    if (result.detected) {
      lastAudio.value = `音轨事件：${audioTypeLabel[result.type ?? ''] ?? '声音'} ${Math.round((result.confidence ?? 0) * 100)}%`
      emit('audio-analyzed', result)
    } else {
      lastAudio.value = '音轨无事件'
    }
  } catch {
    lastAudio.value = '音轨分析请求失败'
  }
}
</script>

<template>
  <article
    :class="
      cn(
        'group relative flex flex-col overflow-hidden rounded-md border bg-shell-900 transition-colors duration-200',
        props.selected
          ? 'border-teal-500/50 shadow-[0_0_0_1px_rgba(62,142,128,0.18)]'
          : 'border-white/[0.08] hover:border-white/20',
      )
    "
    @click="emit('select', props.source)"
  >
    <!-- 画面区域：真实回放或技术占位 -->
    <div class="relative aspect-video w-full overflow-hidden">
      <div
        class="absolute inset-0"
        style="
          background:
            radial-gradient(120% 100% at 50% -10%, rgba(22, 44, 62, 0.95) 0%, rgba(10, 24, 36, 1) 68%),
            linear-gradient(180deg, rgba(10, 24, 36, 0) 40%, rgba(8, 18, 27, 0.6) 100%);
        "
      />
      <template v-if="!props.demo">
        <div class="channel-grid pointer-events-none absolute inset-0 opacity-[0.5]" />
        <div v-if="streaming" class="placeholder-hatch pointer-events-none absolute inset-0 opacity-[0.45]" />
      </template>

      <!-- 演示视频回放 -->
      <video
        v-if="props.demo"
        :key="props.demo.url"
        ref="videoEl"
        :src="props.demo.url"
        class="absolute inset-0 h-full w-full object-cover"
        loop
        playsinline
        autoplay
        @canplay="attemptPlay"
        @playing="setupAudioGraph"
      />

      <!-- 顶部通道信息 -->
      <div class="absolute inset-x-0 top-0 flex items-start justify-between gap-3 p-3">
        <div class="min-w-0">
          <p class="truncate text-xs font-medium text-white/95">{{ props.source.name }}</p>
          <p class="mt-0.5 flex items-center gap-1.5 truncate text-[10px] text-shell-dim/95">
            <span class="font-mono text-shell-dim/80">{{ channel }}</span>
            <span class="text-white/30">/</span>
            {{ props.source.area }}
          </p>
        </div>
        <span
          class="inline-flex shrink-0 items-center gap-1.5 rounded-pill border px-2.5 py-1 text-[10px] font-medium backdrop-blur-sm"
          :class="statusTone"
        >
          <span class="h-1.5 w-1.5 rounded-full" :class="dotTone" />
          {{ deviceStatusMeta[effectiveStatus].label }}
        </span>
      </div>

      <!-- 静音提示 -->
      <button
        v-if="props.demo && mutedByPolicy"
        type="button"
        class="absolute right-3 top-14 inline-flex items-center gap-1.5 rounded-pill border border-white/15 bg-black/60 px-2.5 py-1 text-[10px] font-medium text-white/85 backdrop-blur-sm transition-colors hover:bg-black/75"
        @click.stop="unmute"
      >
        <VolumeX class="h-3 w-3" />
        已静音 · 点击开启声音
      </button>

      <!-- 中央通道状态 -->
      <div v-if="!props.demo" class="absolute inset-0 flex flex-col items-center justify-center gap-2 px-6 text-center">
        <span class="flex h-9 w-9 items-center justify-center rounded-sm border border-white/10 bg-white/[0.04]">
          <VideoOff v-if="offline" class="h-4 w-4 text-danger-500/80" />
          <Radio v-else-if="connecting" class="h-4 w-4 animate-pulse text-brand-100/80" />
          <MonitorPlay v-else class="h-4 w-4 text-shell-dim/95" />
        </span>
        <p class="text-[11px] font-medium text-white/90">{{ centerTitle }}</p>
        <p class="max-w-[240px] text-[10px] leading-4 text-shell-dim/95">{{ centerHint }}</p>

        <div class="mt-1 flex items-center gap-1.5 font-mono text-[10px] text-shell-dim/80">
          <span>{{ props.source.resolution }}</span>
          <span class="text-white/20">·</span>
          <span>配置 {{ props.source.fps }} FPS</span>
          <span v-if="props.source.recognitionEnabled" class="text-white/20">·</span>
          <span v-if="props.source.recognitionEnabled">识别已开启</span>
        </div>
      </div>

      <!-- 底部标记 -->
      <div class="absolute bottom-2.5 left-3 flex items-center gap-1.5">
        <span
          v-if="props.demo"
          class="inline-flex max-w-[280px] items-center gap-1.5 truncate rounded-xs bg-black/55 px-1.5 py-0.5 text-[10px] font-medium text-teal-200 backdrop-blur-sm"
        >
          演示回放 · {{ props.demo.fileName }}
        </span>
        <span
          v-else
          class="rounded-xs bg-black/55 px-1.5 py-0.5 text-[10px] font-medium text-white/90 backdrop-blur-sm"
        >
          测试通道 · 未接入 RTSP
        </span>
        <span
          v-if="!props.demo && effectiveStatus === 'degraded'"
          class="inline-flex items-center gap-1.5 rounded-pill border border-warn-500/50 bg-warn-500/25 px-2.5 py-1 text-[10px] font-medium text-warn-300 backdrop-blur-sm"
        >
          <TriangleAlert class="h-2.5 w-2.5" />
          帧率低于配置
        </span>
      </div>

      <!-- 悬停操作 -->
      <div
        class="absolute inset-x-0 bottom-0 flex items-center justify-end gap-1.5 bg-gradient-to-t from-black/55 to-transparent px-3 pb-8 pt-10 opacity-0 transition-opacity duration-200 group-hover:opacity-100"
      >
        <button
          type="button"
          class="inline-flex h-6 items-center gap-1 rounded-xs border border-white/15 bg-white/10 px-2 text-[10px] text-white/85 backdrop-blur transition-colors hover:bg-white/20"
          @click.stop="fileInput?.click()"
        >
          <Upload class="h-3 w-3" />
          {{ props.demo ? '更换演示视频' : '上传演示视频' }}
        </button>
        <button
          v-if="props.demo"
          type="button"
          class="inline-flex h-6 items-center rounded-xs border border-white/15 bg-white/10 px-2 text-[10px] text-white/85 backdrop-blur transition-colors hover:bg-white/20"
          @click.stop="emit('demo-stop')"
        >
          退出演示
        </button>
        <button
          type="button"
          class="inline-flex h-6 items-center gap-1 rounded-xs border border-white/15 bg-white/10 px-2 text-[10px] text-white/85 backdrop-blur transition-colors hover:bg-white/20"
          @click.stop="emit('expand', props.source)"
        >
          <Maximize2 class="h-3 w-3" />
          单路查看
        </button>
      </div>
      <input ref="fileInput" type="file" accept="video/*" class="hidden" @change="onFileChange" />
    </div>

    <!-- 底部状态栏 -->
    <footer class="flex items-center justify-between gap-2 border-t border-white/[0.07] px-3 py-2">
      <span
        v-if="props.demo"
        class="inline-flex min-w-0 items-center gap-1.5 text-[10px]"
        :class="analyzing ? 'text-warn-300' : 'text-teal-200'"
      >
        <span
          class="h-1.5 w-1.5 shrink-0 rounded-full"
          :class="analyzing ? 'animate-pulse-dot bg-warn-500' : 'bg-teal-500'"
        />
        <span class="truncate">
          {{ analyzing ? '正在分析画面…' : lastAnalysis || '演示识别运行中' }}
          <template v-if="lastAudio"> · {{ lastAudio }}</template>
        </span>
      </span>
      <span
        v-else
        class="inline-flex items-center gap-1 text-[10px]"
        :class="props.source.recognitionEnabled && streaming ? 'text-teal-200' : 'text-shell-dim'"
      >
        <AudioLines v-if="props.source.recognitionEnabled && streaming" class="h-3 w-3" />
        <PauseCircle v-else class="h-3 w-3" />
        {{ props.source.recognitionEnabled ? (streaming ? '识别任务已启用' : '等待视频流') : '识别已暂停' }}
      </span>
      <span class="text-[10px] font-mono text-shell-ink/90">{{ props.source.resolution }}</span>
    </footer>
  </article>
</template>

<style scoped>
.channel-grid {
  background-image: linear-gradient(rgba(255, 255, 255, 0.025) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.025) 1px, transparent 1px);
  background-size: 24px 24px;
}

.placeholder-hatch {
  background-image: repeating-linear-gradient(
    135deg,
    rgba(226, 235, 241, 0.035) 0px,
    rgba(226, 235, 241, 0.035) 1px,
    transparent 1px,
    transparent 9px
  );
}
</style>
