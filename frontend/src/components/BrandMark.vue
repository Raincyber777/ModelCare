<script setup lang="ts">
withDefaults(defineProps<{ size?: number; variant?: 'solid' | 'outline' }>(), {
  size: 34,
  variant: 'solid',
})
</script>

<template>
  <svg :width="size" :height="size" viewBox="0 0 40 40" fill="none" aria-hidden="true">
    <rect
      v-if="variant === 'solid'"
      width="40"
      height="40"
      rx="11"
      fill="rgb(var(--brand-900))"
    />
    <rect
      v-else
      x="0.75"
      y="0.75"
      width="38.5"
      height="38.5"
      rx="10.25"
      stroke="rgb(var(--line-strong))"
      stroke-width="1.5"
    />
    <!-- 照护弧：托举的双手轮廓 -->
    <path
      d="M10 25.4C10 17.6 14.9 13 20 13C25.1 13 30 17.6 30 25.4"
      stroke="rgb(var(--teal-500))"
      stroke-width="2"
      stroke-linecap="round"
    />
    <!-- 生命体征脉冲 -->
    <path
      d="M10.5 28.5H15.2L17.1 24.4L19.6 31.6L22 26.6L23.5 28.5H29.5"
      stroke="rgb(var(--shell-ink) / 0.9)"
      stroke-width="1.7"
      stroke-linecap="round"
      stroke-linejoin="round"
    />
  </svg>
</template>
