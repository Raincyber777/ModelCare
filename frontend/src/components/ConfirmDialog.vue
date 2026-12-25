<script setup lang="ts">
import AppModal from './ui/AppModal.vue'
import AppButton from './ui/AppButton.vue'

const open = defineModel<boolean>('open', { default: false })

const props = withDefaults(
  defineProps<{
    title: string
    description: string
    confirmText?: string
    cancelText?: string
    tone?: 'danger' | 'primary'
    loading?: boolean
  }>(),
  { confirmText: '确认', cancelText: '取消', tone: 'danger', loading: false },
)

const emit = defineEmits<{ confirm: [] }>()
</script>

<template>
  <AppModal v-model:open="open" :title="props.title" size="sm">
    <p class="text-sm leading-6 text-ink-600">{{ props.description }}</p>
    <template #footer>
      <AppButton size="sm" @click="open = false">{{ props.cancelText }}</AppButton>
      <AppButton
        size="sm"
        :variant="props.tone === 'danger' ? 'danger' : 'primary'"
        :loading="props.loading"
        @click="emit('confirm')"
      >
        {{ props.confirmText }}
      </AppButton>
    </template>
  </AppModal>
</template>
