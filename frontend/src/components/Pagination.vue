<script setup lang="ts">
import { computed } from 'vue'
import { ChevronLeft, ChevronRight } from 'lucide-vue-next'
import { cn } from '@/utils/cn'

const props = withDefaults(
  defineProps<{
    total: number
    page: number
    pageSize: number
    label?: string
  }>(),
  { label: '条' },
)

const emit = defineEmits<{ 'update:page': [value: number] }>()

const totalPages = computed(() => Math.max(1, Math.ceil(props.total / props.pageSize)))
const rangeText = computed(() => {
  if (props.total === 0) return `共 0 ${props.label}`
  const start = (props.page - 1) * props.pageSize + 1
  const end = Math.min(props.page * props.pageSize, props.total)
  return `${start}–${end} / 共 ${props.total} ${props.label}`
})

function go(next: number) {
  if (next < 1 || next > totalPages.value || next === props.page) return
  emit('update:page', next)
}
</script>

<template>
  <div class="flex items-center justify-between gap-4 border-t border-line/80 px-1 pt-3">
    <p class="tnum text-xs text-ink-500">{{ rangeText }}</p>
    <div class="flex items-center gap-1">
      <button
        :class="
          cn(
            'flex h-7 w-7 items-center justify-center rounded-xs border border-line text-ink-500 transition-colors',
            props.page <= 1 ? 'cursor-not-allowed opacity-40' : 'hover:border-line-strong hover:text-ink-900',
          )
        "
        aria-label="上一页"
        @click="go(props.page - 1)"
      >
        <ChevronLeft class="h-3.5 w-3.5" />
      </button>
      <span class="tnum px-2 text-xs text-ink-600">{{ props.page }} / {{ totalPages }}</span>
      <button
        :class="
          cn(
            'flex h-7 w-7 items-center justify-center rounded-xs border border-line text-ink-500 transition-colors',
            props.page >= totalPages
              ? 'cursor-not-allowed opacity-40'
              : 'hover:border-line-strong hover:text-ink-900',
          )
        "
        aria-label="下一页"
        @click="go(props.page + 1)"
      >
        <ChevronRight class="h-3.5 w-3.5" />
      </button>
    </div>
  </div>
</template>
