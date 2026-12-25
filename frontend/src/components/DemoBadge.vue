<script setup lang="ts">
import { FlaskConical } from 'lucide-vue-next'
import { cn } from '@/utils/cn'

withDefaults(
  defineProps<{
    tone?: 'light' | 'dark'
    text?: string
    size?: 'xs' | 'sm'
    icon?: boolean
  }>(),
  { tone: 'light', text: '演示数据', size: 'xs', icon: true },
)
</script>

<template>
  <span
    :class="
      cn(
        'inline-flex items-center gap-1 rounded-xs border font-medium tracking-wide',
        size === 'xs' ? 'px-1.5 py-[1px] text-[10px]' : 'px-2 py-0.5 text-xs',
        tone === 'dark'
          ? 'border-white/20 bg-white/[0.07] text-shell-dim'
          : 'border-warn-500/25 bg-warn-100/70 text-warn-600',
      )
    "
    :title="'该数据来自前端演示数据层，不代表真实 AI 推理结果'"
  >
    <FlaskConical v-if="icon" :class="size === 'xs' ? 'h-2.5 w-2.5' : 'h-3 w-3'" />
    {{ text }}
  </span>
</template>
