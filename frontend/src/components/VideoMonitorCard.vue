<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { AudioLines, Maximize2, MonitorPlay, PauseCircle, Radio, TriangleAlert, VideoOff } from 'lucide-vue-next'
import type { VideoSource } from '@/types'
import { deviceStatusMeta } from '@/utils/status'
import { cn } from '@/utils/cn'
import DemoBadge from './DemoBadge.vue'

const props = withDefaults(
  defineProps<{
    source: VideoSource
    active?: boolean
    selected?: boolean
  }>(),
  { active: false, selected: false },
)

const emit = defineEmits<{ select: [source: VideoSource]; expand: [source: VideoSource] }>()

const clock = ref('')
let timer: number | undefined

function tick() {
  const d = new Date()
  const pad = (n: number) => String(n).padStart(2, '0')
  clock.value = `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

onMounted(() => {
  tick()
  timer = window.setInterval(tick, 1000)
})
onBeforeUnmount(() => window.clearInterval(timer))

const meta = computed(() => deviceStatusMeta[props.source.status])
const streaming = computed(() => props.source.status === 'online' || props.source.status === 'degraded')
const offline = computed(() => props.source.status === 'offline')
const connecting = computed(() => props.source.status === 'connecting')

const statusTone = computed(() => {
  if (props.source.status === 'online') return 'bg-ok-500/18 text-ok-100 border-ok-500/35'
  if (props.source.status === 'degraded') return 'bg-warn-500/18 text-warn-100 border-warn-500/35'
  if (props.source.status === 'connecting') return 'bg-brand-500/20 text-brand-100 border-brand-500/35'
  return 'bg-danger-500/16 text-danger-100 border-danger-500/35'
})
</script>

<template>
  <article
    :class="
      cn(
        'group relative flex flex-col overflow-hidden rounded-md border bg-shell-900 transition-all duration-200',
        props.selected
          ? 'border-teal-500/55 shadow-[0_0_0_1px_rgba(62,142,128,0.25)]'
          : 'border-white/[0.08] hover:border-white/20',
      )
    "
    @click="emit('select', props.source)"
  >
    <!-- 画面区域 -->
    <div class="relative aspect-video w-full overflow-hidden">
      <div
        v-if="streaming"
        class="absolute inset-0"
        :style="{
          background:
            'radial-gradient(120% 95% at 50% -10%, rgba(38,94,130,0.55) 0%, rgba(10,24,36,0.96) 60%), radial-gradient(60% 50% at 82% 88%, rgba(62,142,128,0.22) 0%, transparent 70%)',
        }"
      />
      <div v-if="streaming" class="signal-dots absolute inset-0 opacity-60" />

      <!-- 抽象测试画面（非真实视频） -->
      <svg
        v-if="streaming"
        class="absolute inset-0 h-full w-full"
        viewBox="0 0 320 180"
        preserveAspectRatio="xMidYMid slice"
      >
        <defs>
          <linearGradient id="sigArc" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="rgba(111,179,165,0.55)" />
            <stop offset="100%" stop-color="rgba(111,179,165,0.02)" />
          </linearGradient>
        </defs>
        <g fill="none" stroke="url(#sigArc)" stroke-width="1">
          <circle cx="160" cy="104" r="34" stroke-dasharray="2 4" />
          <circle cx="160" cy="104" r="58" stroke-dasharray="3 7" opacity="0.75" />
          <circle cx="160" cy="104" r="86" opacity="0.45" />
          <circle cx="160" cy="104" r="118" opacity="0.22" />
        </g>
        <g stroke="rgba(226,235,241,0.14)" stroke-width="1">
          <line x1="0" y1="104" x2="320" y2="104" />
          <line x1="160" y1="0" x2="160" y2="180" />
        </g>
        <g fill="rgba(226,235,241,0.1)">
          <rect x="24" y="126" width="42" height="30" rx="3" />
          <rect x="254" y="118" width="52" height="38" rx="3" />
        </g>
        <g stroke="rgba(111,179,165,0.5)" stroke-width="1.5" stroke-linecap="round">
          <path d="M148 104h8l4-8 5 16 4-10h7" />
        </g>
      </svg>

      <!-- 扫描线 -->
      <div v-if="streaming" class="sweep">
        <div class="sweep-line" />
      </div>

      <!-- 顶部信息 -->
      <div class="absolute inset-x-0 top-0 flex items-start justify-between gap-3 p-3">
        <div class="min-w-0">
          <p class="truncate text-xs font-medium text-white/95">{{ props.source.name }}</p>
          <p class="mt-0.5 truncate text-[10px] text-shell-dim">{{ props.source.area }}</p>
        </div>
        <span
          class="inline-flex shrink-0 items-center gap-1.5 rounded-xs border px-1.5 py-0.5 text-[10px] font-medium backdrop-blur-sm"
          :class="statusTone"
        >
          <span class="h-1.5 w-1.5 rounded-full" :class="meta.tone === 'ok' ? 'bg-ok-500' : meta.tone === 'warn' ? 'bg-warn-500' : meta.tone === 'danger' ? 'bg-danger-500' : 'bg-brand-500'" />
          {{ meta.label }}
        </span>
      </div>

      <!-- 离线 / 连接中覆盖层 -->
      <div
        v-if="!streaming"
        class="absolute inset-0 flex flex-col items-center justify-center gap-2 bg-shell-900/72 px-4 text-center backdrop-blur-[1.5px]"
      >
        <div class="flex h-9 w-9 items-center justify-center rounded-full border border-white/12 bg-white/[0.05]">
          <VideoOff v-if="offline" class="h-4 w-4 text-danger-500/90" />
          <Radio v-else-if="connecting" class="h-4 w-4 animate-pulse text-brand-100" />
        </div>
        <p class="text-xs font-medium text-white/85">
          {{ offline ? '视频源离线' : '正在建立视频连接' }}
        </p>
        <p class="max-w-[220px] text-[10px] leading-4 text-shell-dim">
          {{ props.source.note ?? '未获取到可用视频流' }}
        </p>
      </div>

      <!-- 施工中的测试信号标记 -->
      <div
        v-if="streaming"
        class="absolute bottom-2.5 left-3 flex items-center gap-1.5 rounded-xs bg-black/45 px-1.5 py-0.5 text-[10px] text-white/75 backdrop-blur-sm"
      >
        <MonitorPlay class="h-3 w-3 text-teal-100/80" />
        测试信号 · 未接入 RTSP
      </div>

      <!-- 帧率 / 延迟 -->
      <div
        v-if="streaming"
        class="absolute bottom-2.5 right-3 flex items-center gap-1.5 rounded-xs bg-black/45 px-1.5 py-0.5 font-mono text-[10px] text-white/75 backdrop-blur-sm"
      >
        <span>{{ props.source.fps }} FPS</span>
        <span class="text-white/25">/</span>
        <span>{{ props.source.latencyMs ?? '—' }} ms</span>
      </div>

      <!-- 时间戳 -->
      <div class="absolute right-3 top-9 font-mono text-[10px] tracking-wider text-white/35">
        {{ clock }}
      </div>

      <!-- 悬停操作 -->
      <div class="absolute inset-x-0 bottom-0 flex items-center justify-end gap-1.5 bg-gradient-to-t from-black/60 to-transparent px-3 pb-9 pt-8 opacity-0 transition-opacity duration-200 group-hover:opacity-100">
        <button
          type="button"
          class="inline-flex h-6 items-center gap-1 rounded-xs border border-white/15 bg-white/10 px-2 text-[10px] text-white/85 backdrop-blur transition-colors hover:bg-white/20"
          @click.stop="emit('expand', props.source)"
        >
          <Maximize2 class="h-3 w-3" />
          单路查看
        </button>
      </div>
    </div>

    <!-- 底部识别状态 -->
    <footer class="flex items-center justify-between gap-2 border-t border-white/[0.07] px-3 py-2">
      <div class="flex items-center gap-2">
        <span
          class="inline-flex items-center gap-1 text-[10px]"
          :class="props.source.recognitionEnabled && streaming ? 'text-teal-100/85' : 'text-shell-dim'"
        >
          <AudioLines v-if="props.source.recognitionEnabled && streaming" class="h-3 w-3" />
          <PauseCircle v-else class="h-3 w-3" />
          {{ props.source.recognitionEnabled ? (streaming ? '识别运行中' : '等待视频流') : '识别已暂停' }}
        </span>
        <span v-if="props.source.status === 'degraded'" class="inline-flex items-center gap-1 text-[10px] text-warn-500">
          <TriangleAlert class="h-3 w-3" />
          帧率异常
        </span>
      </div>
      <div class="flex items-center gap-1.5 text-[10px] text-shell-dim">
        <span class="font-mono">{{ props.source.resolution }}</span>
        <DemoBadge tone="dark" :icon="false" />
      </div>
    </footer>
  </article>
</template>

<style scoped>
.signal-dots {
  background-image: radial-gradient(rgba(226, 235, 241, 0.14) 0.5px, transparent 0.5px);
  background-size: 4px 4px;
}

.sweep {
  position: absolute;
  inset: 0;
  overflow: hidden;
  animation: sweep 7s linear infinite;
}

.sweep-line {
  position: absolute;
  left: 0;
  right: 0;
  top: 0;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(111, 179, 165, 0.45), transparent);
}

@keyframes sweep {
  0% {
    transform: translateY(-100%);
  }
  100% {
    transform: translateY(100%);
  }
}
</style>
