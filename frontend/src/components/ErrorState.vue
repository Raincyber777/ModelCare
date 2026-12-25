<script setup lang="ts">
import { RefreshCw, TriangleAlert } from 'lucide-vue-next'
import AppButton from './ui/AppButton.vue'

defineProps<{ title?: string; description?: string }>()
const emit = defineEmits<{ retry: [] }>()
</script>

<template>
  <div class="flex flex-col items-center justify-center rounded-md border border-danger-500/20 bg-danger-100/40 px-8 py-10 text-center">
    <div class="mb-3 flex h-10 w-10 items-center justify-center rounded-md border border-danger-500/25 bg-surface text-danger-500">
      <TriangleAlert class="h-4.5 w-4.5" />
    </div>
    <p class="text-sm font-medium text-ink-900">{{ title ?? '数据加载失败' }}</p>
    <p class="mt-1 max-w-md text-xs leading-5 text-ink-500">
      {{ description ?? '请确认服务是否可用，或稍后重试。演示模式下请检查 Mock 数据层。' }}
    </p>
    <AppButton class="mt-4" size="sm" @click="emit('retry')">
      <template #icon><RefreshCw class="h-3.5 w-3.5" /></template>
      重新加载
    </AppButton>
  </div>
</template>
