<script setup lang="ts">
import { computed, ref } from 'vue'
import { CalendarRange, Check, ChevronDown } from 'lucide-vue-next'
import { ElDatePicker } from 'element-plus'
import { rangeLabel, rangePresets, type TimeRange } from '@/utils/timeRange'
import AppButton from './ui/AppButton.vue'

const model = defineModel<TimeRange>({ required: true })

const open = ref(false)
const root = ref<HTMLElement | null>(null)
const customRange = ref<[Date, Date] | null>(null)

// 不使用 onClickOutside，改为手动判断：只有点击 root 外部时才关闭
function handleClickOutside(e: MouseEvent) {
  if (!open.value) return
  if (!root.value) return
  // el-date-picker 的 popper 是 body 下的 teleport，不在 root 内
  // 检查点击目标是否在 el-picker 或 el-popper 内
  const target = e.target as HTMLElement
  if (target.closest('.el-picker') || target.closest('.el-popper')) return
  if (!root.value.contains(target)) {
    open.value = false
  }
}

// 用全局 mousedown 监听代替 onClickOutside
let outsideHandler: ((e: MouseEvent) => void) | null = null

function ensureListener() {
  if (outsideHandler) return
  outsideHandler = handleClickOutside
  document.addEventListener('mousedown', outsideHandler)
}

function removeListener() {
  if (outsideHandler) {
    document.removeEventListener('mousedown', outsideHandler)
    outsideHandler = null
  }
}

const label = computed(() => rangeLabel(model.value))

function choose(preset: (typeof rangePresets)[number]['value']) {
  const now = new Date()
  if (preset === 'today') {
    const start = new Date(now)
    start.setHours(0, 0, 0, 0)
    model.value = { preset, from: start.toISOString(), to: now.toISOString() }
  } else if (preset === '24h') {
    model.value = { preset, from: new Date(now.getTime() - 86_400_000).toISOString(), to: now.toISOString() }
  } else if (preset === '7d') {
    model.value = { preset, from: new Date(now.getTime() - 7 * 86_400_000).toISOString(), to: now.toISOString() }
  } else {
    model.value = { preset, from: new Date(now.getTime() - 30 * 86_400_000).toISOString(), to: now.toISOString() }
  }
  open.value = false
  removeListener()
}

function applyCustom() {
  if (!customRange.value || customRange.value.length < 2) return
  model.value = {
    preset: 'custom',
    from: customRange.value[0].toISOString(),
    to: customRange.value[1].toISOString(),
  }
  open.value = false
  removeListener()
}

function openPanel() {
  customRange.value = [new Date(model.value.from), new Date(model.value.to)]
  open.value = !open.value
  if (open.value) ensureListener()
  else removeListener()
}

import { onBeforeUnmount } from 'vue'
onBeforeUnmount(() => removeListener())
</script>

<template>
  <div ref="root" class="relative">
    <button
      type="button"
      class="inline-flex h-9 items-center gap-2 rounded-sm border border-line bg-surface px-3 text-sm text-ink-800 transition-colors hover:border-line-strong"
      @click="openPanel"
    >
      <CalendarRange class="h-3.5 w-3.5 text-ink-400" />
      <span class="whitespace-nowrap">{{ label }}</span>
      <ChevronDown class="h-3.5 w-3.5 text-ink-400 transition-transform" :class="open && 'rotate-180'" />
    </button>

    <Transition name="slide-fade">
      <div
        v-if="open"
        class="absolute right-0 top-[calc(100%+6px)] z-30 w-[420px] rounded-md border border-line bg-surface p-3 shadow-lg"
      >
        <p class="eyebrow mb-2">快捷范围</p>
        <div class="grid grid-cols-2 gap-1.5">
          <button
            v-for="preset in rangePresets"
            :key="preset.value"
            class="flex items-center justify-between rounded-xs border px-2.5 py-1.5 text-xs transition-colors"
            :class="
              model.preset === preset.value
                ? 'border-brand-500/40 bg-brand-50 text-brand-700'
                : 'border-transparent text-ink-600 hover:bg-surface-muted'
            "
            @click="choose(preset.value)"
          >
            {{ preset.label }}
            <Check v-if="model.preset === preset.value" class="h-3 w-3" />
          </button>
        </div>

        <div class="my-3 h-px bg-line/80" />
        <p class="eyebrow mb-2">自定义</p>
        <ElDatePicker
          v-model="customRange"
          type="datetimerange"
          range-separator="至"
          start-placeholder="开始时间"
          end-placeholder="结束时间"
          class="w-full"
          value-format="Date"
          format="YYYY-MM-DD HH:mm"
        />
        <AppButton class="mt-2.5" size="sm" variant="primary" block @click="applyCustom">应用范围</AppButton>
      </div>
    </Transition>
  </div>
</template>
