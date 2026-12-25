<script setup lang="ts">
import { computed } from 'vue'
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

const meta = computed(() => deviceStatusMeta[props.source.status])
const streaming = computed(() => props.source.status === 'online' || props.source.status === 'degraded')
const offline = computed(() => props.source.status === 'offline')
const connecting = computed(() => props.source.status === 'connecting')

const channel = computed(() => {
  const digits = props.source.id.replace(/\D/g, '')
  return `CH-${(digits || '00').padStart(2, '0')}`
})

const statusTone = computed(() => {
  if (props.source.status === 'online') return 'bg-ok-500/16 text-ok-100 border-ok-500/30'
  if (props.source.status === 'degraded') return 'bg-warn-500/16 text-warn-100 border-warn-500/30'
  if (props.source.status === 'connecting') return 'bg-brand-500/18 text-brand-100 border-brand-500/30'
  return 'bg-danger-500/14 text-danger-100 border-danger-500/30'
})

const dotTone = computed(() => {
  if (props.source.status === 'online') return 'bg-ok-500'
  if (props.source.status === 'degraded') return 'bg-warn-500'
  if (props.source.status === 'connecting') return 'bg-brand-500'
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
    <!-- 画面区域：技术占位，不模拟真实视频 -->
    <div class="relative aspect-video w-full overflow-hidden">
      <div
        class="absolute inset-0"
        style="
          background:
            radial-gradient(120% 100% at 50% -10%, rgba(22, 44, 62, 0.95) 0%, rgba(10, 24, 36, 1) 68%),
            linear-gradient(180deg, rgba(10, 24, 36, 0) 40%, rgba(8, 18, 27, 0.6) 100%);
        "
      />
      <div class="channel-grid pointer-events-none absolute inset-0 opacity-[0.5]" />
      <div
        v-if="streaming"
        class="placeholder-hatch pointer-events-none absolute inset-0 opacity-[0.45]"
      />

      <!-- 顶部通道信息 -->
      <div class="absolute inset-x-0 top-0 flex items-start justify-between gap-3 p-3">
        <div class="min-w-0">
          <p class="truncate text-xs font-medium text-white/95">{{ props.source.name }}</p>
          <p class="mt-0.5 flex items-center gap-1.5 truncate text-[10px] text-shell-dim/80">
            <span class="font-mono text-shell-dim/60">{{ channel }}</span>
            <span class="text-white/20">/</span>
            {{ props.source.area }}
          </p>
        </div>
        <span
          class="inline-flex shrink-0 items-center gap-1.5 rounded-xs border px-1.5 py-0.5 text-[10px] font-medium backdrop-blur-sm"
          :class="statusTone"
        >
          <span class="h-1.5 w-1.5 rounded-full" :class="dotTone" />
          {{ meta.label }}
        </span>
      </div>

      <!-- 中央通道状态 -->
      <div class="absolute inset-0 flex flex-col items-center justify-center gap-2 px-6 text-center">
        <span class="flex h-9 w-9 items-center justify-center rounded-sm border border-white/10 bg-white/[0.04]">
          <VideoOff v-if="offline" class="h-4 w-4 text-danger-500/80" />
          <Radio v-else-if="connecting" class="h-4 w-4 animate-pulse text-brand-100/80" />
          <MonitorPlay v-else class="h-4 w-4 text-shell-dim/80" />
        </span>
        <p class="text-[11px] font-medium text-white/85">{{ centerTitle }}</p>
        <p class="max-w-[240px] text-[10px] leading-4 text-shell-dim/65">{{ centerHint }}</p>

        <div class="mt-1 flex items-center gap-1.5 font-mono text-[10px] text-shell-dim/55">
          <span>{{ props.source.resolution }}</span>
          <span class="text-white/20">·</span>
          <span>配置 {{ props.source.fps }} FPS</span>
          <span v-if="props.source.recognitionEnabled" class="text-white/20">·</span>
          <span v-if="props.source.recognitionEnabled">识别已开启</span>
        </div>
      </div>

      <!-- 底部标记 -->
      <div class="absolute bottom-2.5 left-3 flex items-center gap-1.5">
        <span class="rounded-xs bg-black/45 px-1.5 py-0.5 text-[10px] text-white/70 backdrop-blur-sm">
          测试通道 · 未接入 RTSP
        </span>
        <span
          v-if="props.source.status === 'degraded'"
          class="inline-flex items-center gap-1 rounded-xs border border-warn-500/30 bg-warn-500/15 px-1.5 py-0.5 text-[10px] text-warn-100 backdrop-blur-sm"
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
          @click.stop="emit('expand', props.source)"
        >
          <Maximize2 class="h-3 w-3" />
          单路查看
        </button>
      </div>
    </div>

    <!-- 底部状态栏 -->
    <footer class="flex items-center justify-between gap-2 border-t border-white/[0.07] px-3 py-2">
      <span
        class="inline-flex items-center gap-1 text-[10px]"
        :class="props.source.recognitionEnabled && streaming ? 'text-teal-100/80' : 'text-shell-dim'"
      >
        <AudioLines v-if="props.source.recognitionEnabled && streaming" class="h-3 w-3" />
        <PauseCircle v-else class="h-3 w-3" />
        {{ props.source.recognitionEnabled ? (streaming ? '识别任务运行中' : '等待视频流') : '识别已暂停' }}
      </span>
      <span class="flex items-center gap-1.5 text-[10px] text-shell-dim/70">
        <span class="font-mono">{{ props.source.resolution }}</span>
        <DemoBadge tone="dark" :icon="false" />
      </span>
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
