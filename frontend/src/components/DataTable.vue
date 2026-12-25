<script lang="ts">
export interface DataColumn {
  key: string
  label: string
  width?: string
  align?: 'left' | 'center' | 'right'
  headerClass?: string
}
</script>

<script setup lang="ts" generic="T extends { id: string }">
import EmptyState from './EmptyState.vue'
import { Inbox } from 'lucide-vue-next'
import { cn } from '@/utils/cn'

const props = withDefaults(
  defineProps<{
    columns: DataColumn[]
    rows: T[]
    loading?: boolean
    emptyTitle?: string
    emptyDescription?: string
    clickable?: boolean
    selectedId?: string | null
    dense?: boolean
  }>(),
  {
    loading: false,
    clickable: false,
    dense: false,
    emptyTitle: '当前筛选条件下没有记录',
    emptyDescription: '尝试调整筛选条件或时间范围。',
  },
)

const emit = defineEmits<{ 'row-click': [row: T] }>()

const alignClass = { left: 'text-left', center: 'text-center', right: 'text-right' }
</script>

<template>
  <div class="w-full">
    <div class="overflow-x-auto">
      <table class="w-full border-separate border-spacing-0 text-left">
        <thead>
          <tr>
            <th
              v-for="col in props.columns"
              :key="col.key"
              :style="col.width ? { width: col.width } : undefined"
              :class="
                cn(
                  'sticky top-0 z-[1] border-b border-line bg-surface-muted/60 px-3 py-2.5 text-xs font-medium text-ink-500 first:rounded-tl-sm last:rounded-tr-sm',
                  alignClass[col.align ?? 'left'],
                  col.headerClass,
                )
              "
            >
              {{ col.label }}
            </th>
          </tr>
        </thead>
        <tbody v-if="!props.loading">
          <tr
            v-for="row in props.rows"
            :key="row.id"
            :class="
              cn(
                'group border-b border-line/60 transition-colors last:border-0',
                props.clickable && 'cursor-pointer hover:bg-brand-50/45',
                props.selectedId === row.id && 'bg-brand-50/70',
              )
            "
            @click="props.clickable && emit('row-click', row)"
          >
            <td
              v-for="col in props.columns"
              :key="col.key"
              :class="
                cn(
                  'px-3 text-sm text-ink-700',
                  props.dense ? 'py-2.5' : 'py-3.5',
                  alignClass[col.align ?? 'left'],
                )
              "
            >
              <slot :name="`cell-${col.key}`" :row="row" :value="(row as unknown as Record<string, unknown>)[col.key]">
                <span class="tnum">{{ (row as unknown as Record<string, unknown>)[col.key] ?? '—' }}</span>
              </slot>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="props.loading" class="flex flex-col gap-3 px-3 py-6">
      <div v-for="i in 4" :key="i" class="flex items-center gap-4">
        <div class="h-3 w-20 rounded-xs shimmer" />
        <div class="h-3 flex-1 rounded-xs shimmer" />
        <div class="h-3 w-16 rounded-xs shimmer" />
      </div>
    </div>

    <div v-else-if="props.rows.length === 0" class="p-3">
      <EmptyState :title="props.emptyTitle" :description="props.emptyDescription" compact>
        <template #icon><Inbox class="h-4.5 w-4.5" /></template>
      </EmptyState>
    </div>
  </div>
</template>
