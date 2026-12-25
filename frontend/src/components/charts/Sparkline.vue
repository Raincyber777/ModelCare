<script setup lang="ts">
import { computed, ref } from 'vue'
import type { EChartsOption } from 'echarts'
import { useChart } from './useChart'

const props = withDefaults(
  defineProps<{
    data: number[]
    height?: number
    variant?: 'light' | 'dark'
    color?: string
  }>(),
  { height: 56, variant: 'dark', color: '#6fb3a5' },
)

const el = ref<HTMLElement | null>(null)

const option = computed<EChartsOption>(() => ({
  animationDuration: 900,
  grid: { left: 0, right: 0, top: 4, bottom: 0 },
  xAxis: { type: 'category', show: false, boundaryGap: false, data: props.data.map((_, i) => i) },
  yAxis: { type: 'value', show: false },
  tooltip: { show: false },
  series: [
    {
      type: 'line',
      data: props.data,
      smooth: 0.4,
      showSymbol: false,
      lineStyle: { width: 1.6, color: props.color },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(111,179,165,0.28)' },
            { offset: 1, color: 'rgba(111,179,165,0)' },
          ],
        },
      },
    },
  ],
}))

useChart(el, option)
</script>

<template>
  <div ref="el" :style="{ height: `${props.height}px` }" class="w-full" />
</template>
