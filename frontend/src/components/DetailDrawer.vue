<script setup lang="ts">
import AppDrawer from './ui/AppDrawer.vue'

const open = defineModel<boolean>('open', { default: false })

withDefaults(defineProps<{ title: string; subtitle?: string; width?: 'md' | 'lg' }>(), { width: 'md' })
</script>

<template>
  <AppDrawer v-model:open="open" :title="title" :subtitle="subtitle" :width="width">
    <div class="flex flex-col gap-5">
      <slot />
    </div>
    <template v-if="$slots.footer" #footer>
      <slot name="footer" />
    </template>
  </AppDrawer>
</template>
