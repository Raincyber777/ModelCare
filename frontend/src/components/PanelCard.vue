<script setup lang="ts">
import { cn } from '@/utils/cn'

const props = withDefaults(
  defineProps<{
    title?: string
    subtitle?: string
    bodyClass?: string
    padded?: boolean
    tone?: 'light' | 'dark'
  }>(),
  { padded: true, tone: 'light' },
)
</script>

<template>
  <section
    :class="
      cn(
        'flex flex-col overflow-hidden',
        props.tone === 'dark'
          ? 'rounded-xl bg-brand-800 text-shell-ink shadow-[0_30px_60px_-46px_rgba(8,26,42,0.8)]'
          : 'rounded-lg border border-line bg-surface shadow-sm',
      )
    "
  >
    <header v-if="props.title" class="flex items-start justify-between gap-3 px-4 pb-3 pt-3.5">
      <div class="min-w-0">
        <div class="flex items-center gap-2">
          <h2
            class="text-[15px] font-semibold tracking-tight"
            :class="props.tone === 'dark' ? 'text-white' : 'text-ink-900'"
          >
            {{ props.title }}
          </h2>
          <slot name="badge" />
        </div>
        <p v-if="props.subtitle" class="mt-0.5 text-xs text-ink-500" :class="props.tone === 'dark' && 'text-shell-dim/70'">
          {{ props.subtitle }}
        </p>
      </div>
      <div class="flex shrink-0 items-center gap-1.5">
        <slot name="actions" />
      </div>
    </header>
    <div :class="cn('min-h-0 flex-1', props.padded && (props.title ? 'px-4 pb-4' : 'p-4'), props.bodyClass)">
      <slot />
    </div>
  </section>
</template>
