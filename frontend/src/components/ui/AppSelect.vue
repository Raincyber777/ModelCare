<script setup lang="ts">
import { ElOption, ElSelect } from 'element-plus'
import { computed } from 'vue'

export interface SelectOption {
  label: string
  value: string
  disabled?: boolean
}

const model = defineModel<string>({ default: '' })

const props = withDefaults(
  defineProps<{
    options: SelectOption[]
    placeholder?: string
    disabled?: boolean
    size?: 'sm' | 'md'
    invalid?: boolean
    ariaLabel?: string
    tone?: 'light' | 'dark'
  }>(),
  { placeholder: '请选择', disabled: false, size: 'md', invalid: false, tone: 'light' },
)

const classes = computed(() => [
  'care-select',
  props.size === 'sm' && 'care-select--sm',
  props.invalid && 'care-select--invalid',
  props.tone === 'dark' && 'care-select--dark',
  props.disabled && 'is-disabled',
])

const popperClass = computed(() =>
  props.tone === 'dark' ? 'care-select-popper care-select-popper--dark' : 'care-select-popper',
)
</script>

<template>
  <ElSelect
    v-model="model"
    :class="classes"
    :disabled="props.disabled"
    :placeholder="props.placeholder"
    :aria-label="props.ariaLabel"
    :popper-class="popperClass"
    :fit-input-width="true"
    :teleported="true"
  >
    <ElOption
      v-for="option in props.options"
      :key="option.value"
      :label="option.label"
      :value="option.value"
      :disabled="option.disabled"
    />
  </ElSelect>
</template>
