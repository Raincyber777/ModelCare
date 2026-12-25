<script setup lang="ts">
withDefaults(defineProps<{ rows?: number; label?: string }>(), { rows: 5, label: '正在加载' })
</script>

<template>
  <div class="flex flex-col gap-2.5" role="status" :aria-label="label">
    <div class="flex items-center gap-2 pb-1">
      <span class="h-1.5 w-1.5 animate-pulse-dot rounded-full bg-brand-500" />
      <span class="text-xs text-ink-400">{{ label }}</span>
    </div>
    <div v-for="i in rows" :key="i" class="flex items-center gap-4">
      <div class="h-3 w-16 rounded-xs shimmer" />
      <div class="h-3 flex-1 rounded-xs shimmer" />
      <div class="h-3 w-24 rounded-xs shimmer" />
    </div>
  </div>
</template>
