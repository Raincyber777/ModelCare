<script setup lang="ts">
withDefaults(
  defineProps<{
    title: string
    description?: string
    eyebrow?: string
  }>(),
  {},
)
</script>

<template>
  <header class="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
    <div class="min-w-0">
      <p v-if="eyebrow" class="eyebrow mb-1.5 flex items-center gap-2">
        <span class="h-px w-5 bg-line-strong" />
        {{ eyebrow }}
      </p>
      <h1 class="text-2xl font-semibold tracking-tight text-ink-900">{{ title }}</h1>
      <p v-if="description" class="mt-1.5 max-w-2xl text-sm leading-6 text-ink-500">
        {{ description }}
      </p>
      <slot name="meta" />
    </div>
    <div v-if="$slots.actions" class="flex shrink-0 flex-wrap items-center gap-2">
      <slot name="actions" />
    </div>
  </header>
</template>
