<script setup lang="ts">
withDefaults(
  defineProps<{
    title: string
    description?: string
    compact?: boolean
  }>(),
  { compact: false },
)
</script>

<template>
  <div
    class="flex flex-col items-center justify-center rounded-md border border-dashed border-line-strong/70 bg-surface-muted/40 text-center"
    :class="compact ? 'px-5 py-8' : 'px-8 py-14'"
  >
    <div class="mb-3 flex h-10 w-10 items-center justify-center rounded-md border border-line bg-surface text-ink-400 shadow-xs">
      <slot name="icon" />
    </div>
    <p class="text-sm font-medium text-ink-800">{{ title }}</p>
    <p v-if="description" class="mt-1 max-w-sm text-xs leading-5 text-ink-500">{{ description }}</p>
    <div v-if="$slots.action" class="mt-4">
      <slot name="action" />
    </div>
  </div>
</template>
