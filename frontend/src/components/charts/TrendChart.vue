<script setup lang="ts">
import { computed, ref } from 'vue'
import type { EChartsOption } from 'echarts'
import type { TrendPoint } from '@/types'
import { useChart } from './useChart'

const props = withDefaults(
  defineProps<{
    data: TrendPoint[]
    height?: number
    variant?: 'light' | 'dark'
    showAudio?: boolean
  }>(),
  { height: 220, variant: 'light', showAudio: true },
)

const el = ref<HTMLElement | null>(null)

const option = computed<EChartsOption>(() => {
  const dark = props.variant === 'dark'
  const axisColor = dark ? 'rgba(226,235,241,0.42)' : 'rgba(100,118,130,0.55)'
  const splitColor = dark ? 'rgba(255,255,255,0.07)' : 'rgba(14,36,54,0.06)'
  return {
    animationDuration: 700,
    animationEasing: 'cubicOut',
    grid: { left: 4, right: 8, top: 16, bottom: 4, containLabel: true },
    tooltip: {
      trigger: 'axis',
      backgroundColor: dark ? 'rgba(10,24,36,0.94)' : 'rgba(255,255,255,0.98)',
      borderColor: dark ? 'rgba(255,255,255,0.14)' : 'rgba(221,227,224,1)',
      borderWidth: 1,
      padding: [8, 10],
      textStyle: { color: dark ? '#e2ebf1' : '#0e2436', fontSize: 12 },
      axisPointer: { type: 'line', lineStyle: { color: dark ? 'rgba(255,255,255,0.2)' : 'rgba(14,36,54,0.12)' } },
    },
    xAxis: {
      type: 'category',
      data: props.data.map((d) => d.label),
      axisLine: { lineStyle: { color: splitColor } },
      axisTick: { show: false },
      axisLabel: { color: axisColor, fontSize: 11, margin: 10 },
    },
    yAxis: {
      type: 'value',
      splitNumber: 4,
      axisLabel: { color: axisColor, fontSize: 11 },
      splitLine: { lineStyle: { color: splitColor, type: 'dashed' } },
    },
    series: [
      {
        name: '识别行为',
        type: 'bar',
        data: props.data.map((d) => d.recognitions),
        barWidth: props.data.length > 12 ? 8 : 14,
        itemStyle: {
          borderRadius: [3, 3, 0, 0],
          color: dark ? 'rgba(111,179,165,0.85)' : 'rgba(26,72,104,0.82)',
        },
        emphasis: { itemStyle: { color: dark ? '#8fd1c2' : '#0c2438' } },
      },
      ...(props.showAudio
        ? [
            {
              name: '音频事件',
              type: 'line' as const,
              data: props.data.map((d) => d.audioEvents),
              smooth: true,
              symbol: 'circle',
              symbolSize: 5,
              lineStyle: { width: 1.6, color: '#3e8e80' },
              itemStyle: { color: '#3e8e80' },
              areaStyle: {
                color: {
                  type: 'linear' as const,
                  x: 0,
                  y: 0,
                  x2: 0,
                  y2: 1,
                  colorStops: [
                    { offset: 0, color: 'rgba(62,142,128,0.16)' },
                    { offset: 1, color: 'rgba(62,142,128,0)' },
                  ],
                },
              },
            },
          ]
        : []),
    ],
  }
})

useChart(el, option)
</script>

<template>
  <div ref="el" :style="{ height: `${props.height}px` }" class="w-full" />
</template>
