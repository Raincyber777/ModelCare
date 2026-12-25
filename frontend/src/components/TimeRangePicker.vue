<script setup lang="ts">
import { computed, ref } from 'vue'
import { CalendarRange, Check, ChevronDown } from 'lucide-vue-next'
import { onClickOutside } from '@vueuse/core'
import { rangeLabel, rangePresets, toLocalInput, type TimeRange } from '@/utils/timeRange'
import AppButton from './ui/AppButton.vue'

const model = defineModel<TimeRange>({ required: true })

const open = ref(false)
const root = ref<HTMLElement | null>(null)
const customFrom = ref('')
const customTo = ref('')

onClickOutside(root, () => (open.value = false))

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
}

function applyCustom() {
  if (!customFrom.value || !customTo.value) return
  model.value = {
    preset: 'custom',
    from: new Date(customFrom.value).toISOString(),
    to: new Date(customTo.value).toISOString(),
  }
  open.value = false
}

function openPanel() {
  customFrom.value = toLocalInput(model.value.from)
  customTo.value = toLocalInput(model.value.to)
  open.value = !open.value
}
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
        class="absolute right-0 top-[calc(100%+6px)] z-30 w-[300px] rounded-md border border-line bg-surface p-3 shadow-lg"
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
        <div class="flex flex-col gap-1.5">
          <input
            v-model="customFrom"
            type="datetime-local"
            class="h-8 w-full rounded-xs border border-line bg-surface px-2 text-xs text-ink-700 focus:border-brand-500 focus:outline-none"
          />
          <input
            v-model="customTo"
            type="datetime-local"
            class="h-8 w-full rounded-xs border border-line bg-surface px-2 text-xs text-ink-700 focus:border-brand-500 focus:outline-none"
          />
        </div>
        <AppButton class="mt-2.5" size="sm" variant="primary" block @click="applyCustom">应用范围</AppButton>
      </div>
    </Transition>
  </div>
</template>
